#!/usr/bin/env python3
"""Cover 3000x3000 «Le Serate di Inverno», spunto: locandina di Vacanze di Natale '90
(le facce che escono da una palla di neve su cielo azzurro ghiaccio), sgranata,
titolo del video giallo originale, senza fiocchi."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
YT = os.environ.get("YT") == "1"          # YT=1: copertina YouTube 16:9
W, H = (3840, 2160) if YT else (3000, 3000)
S = W; rng = np.random.default_rng(11); B = "/home/user/brokekiddz-studio/brand"
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# fondo bianco neve, come le locandine di riferimento (Vacanze di Natale '83, Natale sul Nilo)
cx, cy, R = 1500, 1230, 1000
bg = np.dstack([np.full((H, W), 246.0), np.full((H, W), 247.0), np.full((H, W), 250.0)])
# angolo in alto a sinistra azzurro che sfuma nel bianco, come il cielo della locandina dell'83
d0 = np.clip(1 - (xx + yy * 1.15) / 2300, 0, 1) ** 1.6
for c, k in enumerate([200, 140, 40]):
    bg[..., c] -= d0 * k
img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
# fiocchi azzurrini leggeri solo nella parte alta
fl = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(fl)
for i in range(500):
    x, y = rng.uniform(0, W), rng.uniform(0, 1300 * H / 3000); q = rng.choice([3, 5, 8, 12], p=[.4, .3, .2, .1])
    d.ellipse((x - q, y - q, x + q, y + q), fill=(255, 255, 255, int(rng.uniform(120, 230))) if d0[int(y), int(x)] > 0.15 else (150, 175, 215, int(rng.uniform(40, 110))))
img.alpha_composite(fl.filter(ImageFilter.GaussianBlur(1.5)))

def sprite(r):
    """grumo di neve con luce dall'alto a sinistra"""
    n = 2 * r; yy_, xx_ = np.mgrid[0:n, 0:n].astype(np.float32)
    dd_ = np.hypot(xx_ - r, yy_ - r) / r
    al = np.clip((1 - dd_) * r / 3, 0, 1)
    lit = np.clip(1 - np.hypot(xx_ - r * 0.6, yy_ - r * 0.55) / (1.5 * r), 0, 1)
    rgb = np.dstack([200 + 55 * lit, 215 + 40 * lit, np.full((n, n), 255.0)])
    return Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA")

def neve(W, H):
    """cumulo di neve morbido (metaball) con luce dall'alto e grana fine"""
    m = Image.new("L", (W, H)); d = ImageDraw.Draw(m)
    for i in range(int(W / 18)):
        r = rng.uniform(H * 0.18, H * 0.42); x = rng.uniform(r * 0.6, W - r * 0.6)
        y = H - rng.uniform(0, H * 0.55)
        d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=255)
    d.rectangle((W * 0.08, H * 0.75, W * 0.92, H), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(H * 0.05)).point(lambda v: 255 if v > 128 else int(v * 1.6) if v > 70 else 0)
    m = m.filter(ImageFilter.GaussianBlur(2))
    A = np.asarray(m).astype(np.float32) / 255
    # luce: più chiaro dove il bordo superiore è vicino
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(H * 0.08))).astype(np.float32) / 255
    sh = np.clip(inner * 1.3, 0, 1)
    tex = cv2.resize(rng.random((H // 6 + 1, W // 6 + 1)).astype(np.float32), (W, H)) * 18
    rgb = np.dstack([196 + 55 * (1 - sh) + tex, 214 + 38 * (1 - sh) + tex, np.full((H, W), 255.0)])
    # parte bassa più in ombra blu
    yy_ = np.arange(H)[:, None] / H
    rgb[..., 0] -= 35 * yy_; rgb[..., 1] -= 22 * yy_
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), A * 255]).astype(np.uint8), "RGBA")

def dipinto(p):
    im = Image.open(p).convert("RGBA")
    A0 = np.asarray(im.getchannel("A")) > 128
    r0 = np.asarray(im.convert("RGB")).astype(np.float32)
    # stessa luce per tutti: in LAB porto media e contrasto di ognuno agli stessi valori
    lab = cv2.cvtColor(np.clip(r0, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    v = lab[A0]; mu, sd = v.mean(axis=0), v.std(axis=0) + 1e-3
    T_MU, T_SD = np.array([138.0, 136.0, 142.0]), np.array([52.0, 7.0, 11.0])
    k = np.array([0.4, 1.0, 1.0])                 # luce: solo un po'; colore: tutto
    lab = (lab - mu) * np.array([1.0, 0.5 + 0.5 * T_SD[1] / sd[1], 0.5 + 0.5 * T_SD[2] / sd[2]]) + mu + k * (T_MU - mu)
    r0 = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    lum = r0.mean(axis=2, keepdims=True); r0 = lum + (r0 - lum) * 0.9
    r0 = np.clip((r0 - 128) * 1.08 + 136, 0, 255).astype(np.uint8)
    rgb = cv2.cvtColor(r0, cv2.COLOR_RGB2BGR)
    # niente effetto dipinto: sui fotogrammi del vlog faceva macchie bianche sulle facce
    mix = rgb
    out = Image.fromarray(cv2.cvtColor(mix, cv2.COLOR_BGR2RGB))
    out = ImageEnhance.Color(out).enhance(1.15); out = ImageEnhance.Contrast(out).enhance(1.05)
    # via l'alone chiaro del ritaglio: stringo il bordo di 2 px
    out.putalpha(im.getchannel("A").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5)))
    return out

def metti(nome, h, ang, x, y, sep=1.0, fade=0.05):
    p = dipinto(f"sorgenti/{nome}.png")
    p = p.resize((int(p.width * h / p.height), h), Image.LANCZOS)
    # taglia: si vede dalla testa fino a 'sep' dell'altezza, il resto è sotto la neve
    p = p.crop((0, 0, p.width, int(h * sep)))
    A = np.asarray(p.getchannel("A")).astype(np.float32)
    fy = np.clip((p.height - np.arange(p.height)[:, None]) / (p.height * fade), 0, 1)
    p.putalpha(Image.fromarray((A * fy).astype(np.uint8)))
    lay = p
    lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))

# piramide come le locandine: dietro piccoli e in alto, davanti grandi.
# nessuno sfuma: il corpo di chi sta dietro sparisce solo dietro chi sta davanti,
# e la fila davanti sparisce dietro la neve e il titolo.
# titolo del video, giallo originale, staccato dal fondo bianco
tt = np.asarray(Image.open("sorgenti/titolo_su_bianco_senza_fiocchi.png").convert("RGB")).astype(np.float32)
a = np.clip((np.max((255 - tt) / 255, axis=2) - 0.04) / 0.96, 0, 1)
# via i fiocchi di neve staccati: restano solo le lettere
n_, lab_, st_, _ = cv2.connectedComponentsWithStats((a > 0.15).astype(np.uint8))
tiene = np.isin(lab_, [i for i in range(1, n_) if st_[i, 4] > 100000])
a = a * (cv2.dilate(tiene.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
c = np.where(a[..., None] > 0, (tt - 255 * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0)
c = np.clip(c, 0, 255).astype(np.uint8)
tit = Image.fromarray(np.dstack([c, (a * 255).astype(np.uint8)]), "RGBA")
tit = tit.crop(Image.fromarray((a > 0.3).astype(np.uint8) * 255).getbbox())
tw = 1600 if YT else 2250; tit = tit.resize((tw, int(tit.height * tw / tit.width)), Image.LANCZOS)
TX, TY = (W - tw) // 2, (1150 if YT else 1610)
# taglio netto a metà altezza di «Le Serate»
righe = np.asarray(tit.getchannel("A")).astype(np.float32).sum(axis=1)
gap = int(np.argmin(righe[int(tit.height * 0.35):int(tit.height * 0.65)])) + int(tit.height * 0.35)
TAGLIO = TY + gap // 2

# tutti, dal vlog: posti calcolati da piramide.py (chi è più in fondo va disegnato prima)
import json
def metti_top(nome, h, x, ytop):
    p = dipinto(f"sorgenti/{nome}.png")
    p = p.resize((int(p.width * h / p.height), h), Image.LANCZOS)
    img.alpha_composite(p, (int(x - p.width / 2), int(ytop)))
for g in reversed(json.load(open("folla_yt.json" if YT else "folla.json"))):
    metti_top(g["nome"], g["h"], g["x"], g["ytop"])
# davanti (Ace, dearwave, djurann) sono i primi di folla.json: vengono disegnati per ultimi

# sotto il taglio: neve bianca piena
img.paste((246, 247, 250, 255), (0, TAGLIO, W, H))

# sgranato solo il fotografico (persone e fondo), come Vacanze di Natale '90
low = img.convert("RGB").resize((int(W * 1300 / 3000), int(H * 1300 / 3000)), Image.BILINEAR).resize((W, H), Image.BICUBIC)
o = np.asarray(low).astype(np.float32)
o += rng.normal(0, 15, (H, W, 1)) + rng.normal(0, 5, (H, W, 3))
o = cv2.GaussianBlur(np.clip(o, 0, 255), (0, 0), 0.7)
img = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert("RGBA")

# titolo, crediti e B★ nitidi sopra di noi
BLU = (40, 52, 150)
img.alpha_composite(tit, (TX, TY))
dd = ImageDraw.Draw(img)
for txt, sz, y in ([("ACE SAVOIA  ·  DEARWAVE", 76, 1965), ("prod. DJURANN", 52, 2060)] if YT else [("ACE SAVOIA  ·  DEARWAVE", 120, 2760), ("prod. DJURANN", 78, 2895)]):
    f = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", sz); w = dd.textlength(txt, font=f)
    dd.text(((W - w) / 2, y), txt, font=f, fill=BLU)
lg = Image.open(f"{B}/loghi/BK_B-stella_nero.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
lw = 190 if YT else 230; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
blu = Image.new("RGBA", lg.size, BLU + (255,)); blu.putalpha(lg.getchannel("A"))
img.alpha_composite(blu, (W - lw - 110, H - lg.height - 90))

# grana leggera su tutto, senza sfocare, per tenere insieme scritte e foto
o = np.asarray(img.convert("RGB")).astype(np.float32) + rng.normal(0, 5, (H, W, 1))
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save("output/youtube_serate_di_inverno_3840x2160.jpg" if YT else "output/cover_serate_di_inverno_palla_3000.jpg", quality=95)
print("ok")
