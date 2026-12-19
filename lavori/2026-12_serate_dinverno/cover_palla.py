#!/usr/bin/env python3
"""Cover 3000x3000 «Le Serate di Inverno», spunto: locandina di Vacanze di Natale '90
(le facce che escono da una palla di neve su cielo azzurro ghiaccio), sgranata,
titolo del video ricolorato in arancione saturo."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S = 3000; rng = np.random.default_rng(11); B = "/home/user/brokekiddz-studio/brand"
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)

# cielo blu ghiaccio con raggi di luce dal centro della palla
cx, cy, R = 1500, 1230, 1000
rr = np.hypot(xx - cx, yy - cy); ang = np.arctan2(yy - cy, xx - cx)
base = np.dstack([np.full((S, S), 18), np.full((S, S), 70), np.full((S, S), 170)]).astype(np.float32)
glow = np.clip(1 - rr / 2100, 0, 1) ** 1.5
rays = (0.5 + 0.5 * np.sin(ang * 23 + np.sin(ang * 7) * 2)) ** 6 * np.clip(1 - rr / 2600, 0, 1)
for c, k in enumerate([150, 170, 85]):
    base[..., c] += glow * k + rays * k * 0.45
img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
# montagne innevate in alto
m = Image.new("L", (S, S)); d = ImageDraw.Draw(m)
pts = [(0, 700)]; x = 0
while x < S:
    x += rng.uniform(120, 260); pts.append((x, rng.uniform(260, 620)))
pts += [(S, 760), (S, 0), (0, 0)]
d.polygon(pts, fill=150); m = m.filter(ImageFilter.GaussianBlur(14))
mm = np.asarray(m).astype(np.float32) / 255 * np.clip(1 - yy / 900, 0, 1)
img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (S, S), (215, 235, 255)).split(), Image.fromarray((mm * 255).astype(np.uint8)))))

# palla di neve grumosa
noise = cv2.resize(rng.random((60, 60)).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC)
edge = R + (noise - 0.5) * 160
ball = np.clip((edge - rr) / 30, 0, 1)
shade = np.clip(1 - (rr / R) ** 3, 0, 1)
col = np.dstack([235 - 40 * (1 - shade), 243 - 25 * (1 - shade), np.full((S, S), 255.0)])
img.alpha_composite(Image.fromarray(np.dstack([col, ball * 255]).astype(np.uint8), "RGBA"))

sp = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(sp)
for i in range(3000):
    a_ = rng.uniform(0, 2 * math.pi); r_ = R + abs(rng.normal(0, 140)); q = rng.uniform(2, 10)
    d.ellipse((cx + r_ * math.cos(a_) - q, cy + r_ * math.sin(a_) - q, cx + r_ * math.cos(a_) + q, cy + r_ * math.sin(a_) + q), fill=(255, 255, 255, int(rng.uniform(120, 255))))
img.alpha_composite(sp)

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

# gruppo stretto, tutti attaccati (dal vlog «100% apriliano»; djurann dal video):
# i corpi continuano dietro chi sta davanti e finiscono sotto il cumulo di neve
metti("clod", 900, 5, 640, 880, fade=0.16)
metti("reddo", 960, -3, 1150, 830, fade=0.16)
metti("bayern", 930, 2, 1660, 820, fade=0.16)       # djurann, sopra Ace tra Reddo e Skunk
metti("skunk", 930, -5, 2220, 860, fade=0.16)
metti("bimba", 880, 7, 470, 1420)
metti("luke", 900, -7, 2560, 1400)
metti("dear_vlog", 1320, 3, 1210, 1380)
metti("ace_vlog", 1260, -3, 1890, 1390)

# banco di neve unico, morbido, davanti a tutti
m = Image.new("L", (S, S)); d = ImageDraw.Draw(m)
for i in range(70):
    x = rng.uniform(180, 2820); r = rng.uniform(140, 300)
    y = 1760 + rng.uniform(-60, 100) + 0.00012 * (x - 1500) ** 2
    d.ellipse((x - r, y - r * 0.75, x + r, y + r * 0.75), fill=255)
for i in range(40):  # grumi sopra il bordo
    x = rng.uniform(200, 2800); r = rng.uniform(50, 120); y = 1700 + 0.00012 * (x - 1500) ** 2 + rng.uniform(-40, 60)
    d.ellipse((x - r, y - r, x + r, y + r), fill=255)
m = m.filter(ImageFilter.GaussianBlur(30)).point(lambda v: 255 if v > 120 else 0).filter(ImageFilter.GaussianBlur(3))
A = np.asarray(m).astype(np.float32) / 255
inner = np.asarray(m.filter(ImageFilter.GaussianBlur(70))).astype(np.float32) / 255
tex = cv2.resize(rng.random((S // 8, S // 8)).astype(np.float32), (S, S)) * 16
sh_ = np.clip(inner * 1.25, 0, 1)
rgb = np.dstack([200 + 55 * (1 - sh_) + tex, 216 + 39 * (1 - sh_) + tex, np.full((S, S), 255.0)])
img.alpha_composite(Image.fromarray(np.dstack([np.clip(rgb, 0, 255), A * 255]).astype(np.uint8), "RGBA"))
sp = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(sp)
for i in range(1200):
    x = rng.uniform(150, 2850); y = 1700 + 0.00012 * (x - 1500) ** 2 - abs(rng.normal(0, 90)); q = rng.uniform(2, 9)
    d.ellipse((x - q, y - q, x + q, y + q), fill=(255, 255, 255, int(rng.uniform(140, 255))))
img.alpha_composite(sp)

# titolo del video, ricolorato arancione saturo
tt = np.asarray(Image.open("sorgenti/titolo_su_bianco.png").convert("RGB")).astype(np.float32)
a = np.clip((np.max((255 - tt) / 255, axis=2) - 0.04) / 0.96, 0, 1)
c = np.where(a[..., None] > 0, (tt - 255 * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0)
hsv = cv2.cvtColor(np.clip(c, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
gial = (hsv[..., 0] > 15) & (hsv[..., 0] < 40) & (hsv[..., 1] > 80)
hsv[..., 0] = np.where(gial, 11, hsv[..., 0]); hsv[..., 1] = np.where(gial, 255, hsv[..., 1])
blu = (hsv[..., 0] > 100) & (hsv[..., 0] < 140)
hsv[..., 2] = np.where(blu, hsv[..., 2] * 0.55, hsv[..., 2])
c = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
tit = Image.fromarray(np.dstack([c, (a * 255).astype(np.uint8)]), "RGBA")
tit = tit.crop(Image.fromarray((a > 0.3).astype(np.uint8) * 255).getbbox())
tw = 1950; tit = tit.resize((tw, int(tit.height * tw / tit.width)), Image.LANCZOS)
img.alpha_composite(tit, ((S - tw) // 2, 1960))

dd = ImageDraw.Draw(img)
for txt, sz, y in [("ACE SAVOIA  ·  DEARWAVE", 125, 2815)]:
    f = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", sz); w = dd.textlength(txt, font=f)
    dd.text(((S - w) / 2 + 6, y + 6), txt, font=f, fill=(15, 30, 80)); dd.text(((S - w) / 2, y), txt, font=f, fill=(255, 250, 240))

# sgranato: risoluzione bassa ripresa su, grana forte e un po' di colore nella grana
low = img.convert("RGB").resize((1150, 1150), Image.BILINEAR).resize((S, S), Image.BICUBIC)
o = np.asarray(low).astype(np.float32)
o += rng.normal(0, 16, (S, S, 1)) + rng.normal(0, 6, (S, S, 3))
o = cv2.GaussianBlur(np.clip(o, 0, 255), (0, 0), 0.8)
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save("output/cover_serate_di_inverno_palla_3000.jpg", quality=93)
print("ok")
