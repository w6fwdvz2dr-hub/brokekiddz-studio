#!/usr/bin/env python3
"""Cover 3000x3000 «Le Serate di Inverno», spunto: locandina di Vacanze di Natale '90
(le facce che escono da una palla di neve su cielo azzurro ghiaccio), sgranata,
titolo del video ricolorato in arancione saturo."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S = 3000; rng = np.random.default_rng(11); B = "/home/user/brokekiddz-studio/brand"
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)

# fondo bianco neve, come le locandine di riferimento (Vacanze di Natale '83, Natale sul Nilo)
cx, cy, R = 1500, 1230, 1000
bg = np.dstack([np.full((S, S), 246.0), np.full((S, S), 247.0), np.full((S, S), 250.0)])
# angolo in alto a sinistra azzurro che sfuma nel bianco, come il cielo della locandina dell'83
d0 = np.clip(1 - (xx + yy * 1.15) / 2300, 0, 1) ** 1.6
for c, k in enumerate([200, 140, 40]):
    bg[..., c] -= d0 * k
img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
# fiocchi azzurrini leggeri solo nella parte alta
fl = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(fl)
for i in range(500):
    x, y = rng.uniform(0, S), rng.uniform(0, 1300); q = rng.choice([3, 5, 8, 12], p=[.4, .3, .2, .1])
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
    mu = r0[A0].mean(axis=0); g = mu.mean()
    r0 = np.clip(r0 * (0.55 + 0.45 * g / mu), 0, 255)          # grey world a metà
    r0 = r0 * np.array([0.97, 1.0, 1.05])                        # luce di neve, un filo fredda
    lum = r0.mean(axis=2, keepdims=True); r0 = lum + (r0 - lum) * 0.9
    r0 = np.clip((r0 - 128) * 1.08 + 136, 0, 255).astype(np.uint8)
    rgb = cv2.cvtColor(r0, cv2.COLOR_RGB2BGR)
    st = cv2.stylization(rgb, sigma_s=20, sigma_r=0.2)
    mix = cv2.addWeighted(rgb, 0.5, st, 0.5, 0)
    out = Image.fromarray(cv2.cvtColor(mix, cv2.COLOR_BGR2RGB))
    out = ImageEnhance.Color(out).enhance(1.3); out = ImageEnhance.Contrast(out).enhance(1.15)
    out.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(1.5)))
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
tt = np.asarray(Image.open("sorgenti/titolo_su_bianco.png").convert("RGB")).astype(np.float32)
a = np.clip((np.max((255 - tt) / 255, axis=2) - 0.04) / 0.96, 0, 1)
c = np.where(a[..., None] > 0, (tt - 255 * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0)
c = np.clip(c, 0, 255).astype(np.uint8)
tit = Image.fromarray(np.dstack([c, (a * 255).astype(np.uint8)]), "RGBA")
tit = tit.crop(Image.fromarray((a > 0.3).astype(np.uint8) * 255).getbbox())
tw = 2250; tit = tit.resize((tw, int(tit.height * tw / tit.width)), Image.LANCZOS)
TX, TY = (S - tw) // 2, 1610
# riga vuota fra «Le Serate» e «di Inverno»: il taglio va a metà della prima riga
righe = np.asarray(tit.getchannel("A")).astype(np.float32).sum(axis=1)
mezzo = tit.height // 2
gap = int(np.argmin(righe[int(tit.height * 0.35):int(tit.height * 0.65)])) + int(tit.height * 0.35)
TAGLIO = TY + int(gap * 0.36)        # il taglio entra nella parte alta di «Le Serate»
tit_su = tit.crop((0, 0, tw, TAGLIO - TY))
tit_giu = tit.crop((0, TAGLIO - TY, tw, tit.height))

# fila in alto (piccoli): il fondo del corpo finisce dietro le teste davanti
metti("clod_sara", 520, 0, 1500, 745, fade=0.01)   # CLOD con Sara
metti("reddo", 560, -3, 930, 750, fade=0.01)
metti("ea7", 540, 3, 2080, 750, fade=0.01)
# ai lati, dritti, dietro la scritta: escono spalle e mano
metti("bimba", 620, 0, 400, TAGLIO - 250, fade=0.01)   # vicino ad Ace
metti("skunk", 700, 0, 2600, TAGLIO - 290, fade=0.01)  # vicino a dearwave
# metà alta di «Le Serate» dietro di noi
img.alpha_composite(tit_su, (TX, TY))
# davanti, grandi: Ace a sinistra, djurann in mezzo, dearwave a destra
metti("bayern_pulito", 1300, 0, 1500, 1330, fade=0.01)
metti("ace_vlog", 1320, 4, 860, 1400, fade=0.01)
metti("dear_vlog", 1320, -3, 2140, 1400, fade=0.01)

# neve: il bordo passa a metà di «Le Serate» e taglia i corpi
xs = np.arange(S)
top = TAGLIO + 14 * np.sin(xs / 260.0) + 8 * np.sin(xs / 97.0 + 1.3)
yy2 = np.arange(S)[:, None]
m = np.clip((yy2 - top[None, :]) / 10.0, 0, 1)
ombra = np.clip(1 - (yy2 - top[None, :]) / 120.0, 0, 1) * (yy2 > top[None, :])
neve_rgb = np.dstack([246 - 18 * ombra, 247 - 12 * ombra, 250 - 4 * ombra])
img.alpha_composite(Image.fromarray(np.dstack([neve_rgb, m * 255]).astype(np.uint8), "RGBA"))
# metà bassa di «Le Serate» e «di Inverno» davanti a noi
img.alpha_composite(tit_giu, (TX, TAGLIO))

dd = ImageDraw.Draw(img)
for txt, sz, y in [("ACE SAVOIA  ·  DEARWAVE", 120, 2760), ("prod. DJURANN", 78, 2895)]:
    f = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", sz); w = dd.textlength(txt, font=f)
    dd.text(((S - w) / 2, y), txt, font=f, fill=(40, 52, 150))
lg = Image.open(f"{B}/loghi/BK_B-stella_nero.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
lw = 230; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
img.alpha_composite(lg, (S - lw - 110, S - lg.height - 110))

# sgranato: risoluzione bassa ripresa su, grana forte e un po' di colore nella grana
low = img.convert("RGB").resize((1150, 1150), Image.BILINEAR).resize((S, S), Image.BICUBIC)
o = np.asarray(low).astype(np.float32)
o += rng.normal(0, 16, (S, S, 1)) + rng.normal(0, 6, (S, S, 3))
o = cv2.GaussianBlur(np.clip(o, 0, 255), (0, 0), 0.8)
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save("output/cover_serate_di_inverno_palla_3000.jpg", quality=93)
print("ok")
