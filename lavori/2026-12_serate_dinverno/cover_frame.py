#!/usr/bin/env python3
"""Cover Spotify 3000x3000 da un fotogramma del video, con titolo giallo originale.
Uso: python3 cover_frame.py  -> output/spotify_frame_<t>.jpg per ogni prova."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
B = "/home/user/brokekiddz-studio/brand"; S = 3000
rng = np.random.default_rng(7)

# titolo staccato dal bianco (come cover_palla.py)
tt = np.asarray(Image.open("sorgenti/titolo_su_bianco_senza_fiocchi.png").convert("RGB")).astype(np.float32)
a = np.clip((np.max((255 - tt) / 255, axis=2) - 0.04) / 0.96, 0, 1)
n_, lab_, st_, _ = cv2.connectedComponentsWithStats((a > 0.15).astype(np.uint8))
tiene = np.isin(lab_, [i for i in range(1, n_) if st_[i, 4] > 100000])
a = a * (cv2.dilate(tiene.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
c = np.clip(np.where(a[..., None] > 0, (tt - 255 * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0), 0, 255).astype(np.uint8)
# i riflessi bianchi dentro le lettere restano bianchi (non bucati sulla foto)
from scipy.ndimage import binary_fill_holes
pieno = binary_fill_holes(a > 0.5)
c = np.where(pieno[..., None], tt, c).astype(np.uint8)
a = np.maximum(a, pieno.astype(np.float32))
TIT = Image.fromarray(np.dstack([c, (a * 255).astype(np.uint8)]), "RGBA")
TIT = TIT.crop(Image.fromarray((a > 0.3).astype(np.uint8) * 255).getbbox())

CREMA = (243, 239, 230)
PROVE = [  # fotogramma, x0 del ritaglio quadrato 2160 nel 4K, larghezza titolo, y titolo (None = in basso)
    ("70", 900, 2100, None), ("110", 560, 2100, None), ("130", 360, 2000, None), ("134", 900, 1550, 70),
]
for t, x0, tw, ty in PROVE:
    fr = Image.open(f"sorgenti/frame_{t}.png").convert("RGB").crop((x0, 0, x0 + 2160, 2160)).resize((S, S), Image.LANCZOS)
    o = np.asarray(fr).astype(np.float32)
    # scurisce il fondo per far leggere titolo e nomi
    g = np.clip((np.arange(S) - S * 0.62) / (S * 0.38), 0, 1) ** 1.4
    o *= (1 - 0.7 * g)[:, None, None]
    if ty is not None:
        g2 = np.clip(1 - np.arange(S) / (S * 0.3), 0, 1) ** 1.4
        o *= (1 - 0.5 * g2)[:, None, None]
    o += rng.normal(0, 9, (S, S, 1))
    img = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert("RGBA")
    tit = TIT.resize((tw, int(TIT.height * tw / TIT.width)), Image.LANCZOS)
    img.alpha_composite(tit, ((S - tw) // 2, ty if ty is not None else S - tit.height - 360))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", 110); txt = "ACE SAVOIA  ·  DEARWAVE"
    d.text(((S - d.textlength(txt, font=f)) / 2, S - 270), txt, font=f, fill=CREMA)
    f2 = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", 70); txt = "prod. DJURANN"
    d.text(((S - d.textlength(txt, font=f2)) / 2, S - 140), txt, font=f2, fill=CREMA)
    lg = Image.open(f"{B}/loghi/BK_B-stella_crema.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
    lw = 220; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    img.alpha_composite(lg, (S - lw - 110, S - lg.height - 110))
    img.convert("RGB").save(f"output/spotify_frame_{t}.jpg", quality=93)
    print(t)
