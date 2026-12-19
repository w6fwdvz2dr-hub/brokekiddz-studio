#!/usr/bin/env python3
"""Cover Spotify 3000x3000: dearwave (66 s) e Ace (167 s) scontornati dal video,
sul fondo del camino col banner broke kiddz (49 s), titolo giallo del video, B★ piccolo."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import binary_fill_holes
B = "/home/user/brokekiddz-studio/brand"; S = 3000; CREMA = (243, 239, 230)
rng = np.random.default_rng(11)

# titolo staccato dal bianco, riflessi pieni
tt = np.asarray(Image.open("sorgenti/titolo_su_bianco_senza_fiocchi.png").convert("RGB")).astype(np.float32)
a = np.clip((np.max((255 - tt) / 255, axis=2) - 0.04) / 0.96, 0, 1)
n_, lab_, st_, _ = cv2.connectedComponentsWithStats((a > 0.15).astype(np.uint8))
a = a * (cv2.dilate(np.isin(lab_, [i for i in range(1, n_) if st_[i, 4] > 100000]).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
c = np.clip(np.where(a[..., None] > 0, (tt - 255 * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0), 0, 255)
pieno = binary_fill_holes(a > 0.5)
c = np.where(pieno[..., None], tt, c).astype(np.uint8); a = np.maximum(a, pieno.astype(np.float32))
TIT = Image.fromarray(np.dstack([c, (a * 255).astype(np.uint8)]), "RGBA")
TIT = TIT.crop(Image.fromarray((a > 0.3).astype(np.uint8) * 255).getbbox())

# fondo: camino e banner, quadrato
X0 = 900
img = Image.open("sorgenti/fondo_camino_49_pulito.png").convert("RGB").crop((X0, 0, X0 + 2160, 2160)).resize((S, S), Image.LANCZOS)
img = img.filter(ImageFilter.GaussianBlur(3)).convert("RGBA")

tw = 2300; tit = TIT.resize((tw, int(TIT.height * tw / TIT.width)), Image.LANCZOS)
TY = 90

def persona(f, h, cx, flip=False):
    p = Image.open(f).convert("RGBA")
    al = p.getchannel("A").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5)); p.putalpha(al)
    if flip: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    p = p.resize((int(p.width * h / p.height), h), Image.LANCZOS)
    img.alpha_composite(p, (int(cx - p.width / 2), S - h + 40))

H = S - (TY + tit.height) + 60
persona("sorgenti/ace_167.png", int(H * 0.84), 1850)
persona("sorgenti/dear_66.png", H, 720)

o = np.asarray(img.convert("RGB")).astype(np.float32)
g = np.clip((np.arange(S) - S * 0.70) / (S * 0.30), 0, 1) ** 1.3
o *= (1 - 0.75 * g)[:, None, None]
o += rng.normal(0, 10, (S, S, 1)) + rng.normal(0, 3, (S, S, 3))
img = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert("RGBA")

img.alpha_composite(tit, ((S - tw) // 2, TY))
d = ImageDraw.Draw(img)
f = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", 120); t = "ACE SAVOIA  ·  DEARWAVE"
d.text(((S - d.textlength(t, font=f)) / 2, S - 300), t, font=f, fill=CREMA)
f2 = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", 76); t = "prod. DJURANN"
d.text(((S - d.textlength(t, font=f2)) / 2, S - 150), t, font=f2, fill=CREMA)
lg = Image.open(f"{B}/loghi/BK_B-stella_crema.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
lw = 190; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
img.alpha_composite(lg, (S - lw - 110, S - lg.height - 110))
img.convert("RGB").save("output/spotify_duo.jpg", quality=93)
