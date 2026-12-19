#!/usr/bin/env python3
"""Cover Spotify 3000x3000 di «Le Serate di Inverno».
Base: fotogramma del video al secondo 19 (Ace Savoia e dearwave insieme). Titolo: preso dal video (secondo 2.4,
su fondo bianco) e scontornato col metodo color-to-alpha."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = "/home/user/brokekiddz-studio/brand"
S = 3000

# titolo: bianco -> trasparente
t = np.asarray(Image.open("sorgenti/titolo_su_bianco.png").convert("RGB")).astype(np.float32)
a = np.max((255 - t) / 255, axis=2)
a = np.clip((a - 0.04) / 0.96, 0, 1)
col = np.where(a[..., None] > 0, (t - 255 * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0)
tit = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
tit = Image.fromarray(tit, "RGBA")
tit = tit.crop(Image.fromarray((a > 0.3).astype(np.uint8) * 255).getbbox())

# base: quadrato sul camino
f = Image.open("sorgenti/ace_dearwave_19s.png").convert("RGB")
x0 = 1150
base = f.crop((x0, 0, x0 + 2160, 2160)).resize((S, S), Image.LANCZOS)
# leggero scurimento in alto per il titolo e in basso per i nomi
g = np.zeros((S, S), np.float32)
y = np.arange(S)[:, None]
g += np.clip(1 - y / 700, 0, 1) ** 1.6 * 0.6
g += np.clip((y - 2000) / 1000, 0, 1) ** 1.3 * 0.55
bn = np.asarray(base).astype(np.float32) * (1 - g[..., None])
base = Image.fromarray(bn.astype(np.uint8)).convert("RGBA")

# titolo grande in alto, leggermente fuori dai bordi
tw = 1720
tit = tit.resize((tw, int(tit.height * tw / tit.width)), Image.LANCZOS)
base.alpha_composite(tit, ((S - tw) // 2, S - tit.height - 40))

# nomi in basso, stile titoli del video (condensato bianco)
d = ImageDraw.Draw(base)
fn = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", 150)
txt = "ACE SAVOIA  ·  DEARWAVE"
w = d.textlength(txt, font=fn)
d.text(((S - w) / 2, 90), txt, font=fn, fill=(243, 239, 230))
fp = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", 90)
p = "prod. DJURANN"
w = d.textlength(p, font=fp)
d.text(((S - w) / 2, 290), p, font=fp, fill=(243, 239, 230))

# grana
out = np.asarray(base.convert("RGB")).astype(np.float32)
rng = np.random.default_rng(7)
out += rng.normal(0, 9, (S, S, 1))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save("output/cover_serate_di_inverno_3000.jpg", quality=95)
print("ok")
