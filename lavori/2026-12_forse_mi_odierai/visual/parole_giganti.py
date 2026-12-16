#!/usr/bin/env python3
"""Parole giganti a tempo per il visual di «forse mi odierai».
Testo = quello scritto da dearwave (testo/testo.txt); tempi = Whisper large-v3 sulla voce separata.
Crea OUT/parole.mov (traccia trasparente 1920x1080, 24 fps) da sovrapporre al montaggio.
uso: python3 parole_giganti.py OUT_DIR"""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.abspath(sys.argv[1]); D = f"{OUT}/parole"; os.makedirs(D, exist_ok=True)
FPS, DUR, BR = 24, 192.0, "/home/user/brokekiddz-studio/brand"
CREMA, GIALLO = (243, 239, 230, 255), (233, 245, 27, 255)

def font(size):
    f = ImageFont.truetype(f"{BR}/font/Unbounded-VF.ttf", size)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    return f

def cartello(righe, size, giallo=()):
    """righe: lista di stringhe, centrate; le righe in `giallo` (indici) in giallo."""
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    f = font(size); d = ImageDraw.Draw(im)
    alt = int(size * 1.08); y = (1080 - alt * len(righe)) // 2 - int(size * 0.08)
    ombra = Image.new("RGBA", im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ombra)
    for k, r in enumerate(righe):
        x = (1920 - d.textlength(r, font=f)) / 2
        do.text((x + 6, y + k * alt + 8), r, font=f, fill=(14, 14, 14, 170))
        d.text((x, y + k * alt), r, font=f, fill=GIALLO if k in giallo else CREMA)
    return Image.alpha_composite(ombra.filter(ImageFilter.GaussianBlur(10)), im)

cues = []  # (inizio, fine, immagine)
def frase(tempi, testi, fine, size=170, giallo=lambda k: ()):
    """costruisce la frase parola per parola: testi[k] compare a tempi[k]"""
    for k, (t, r) in enumerate(zip(tempi, testi)):
        cues.append((t, tempi[k + 1] if k + 1 < len(tempi) else fine, cartello(r, size, giallo(k))))

# strofa 1
frase([46.74, 47.14, 47.44], [["ALLE"], ["ALLE 3"], ["ALLE 3", "DEL MATTINO"]], 48.40)
frase([48.44, 49.18], [["CLOD"], ["CLOD E REDDO"]], 50.30, giallo=lambda k: (0,))
# ritornelli
for c, (a, b, c2, c3, c4) in enumerate([(78.50, 78.82, 79.94, 81.02, 82.30), (150.50, 150.78, 151.94, 153.02, 154.30)]):
    frase([a, b], [["COME"], ["COME STAI?"]], 79.38 if c == 0 else 151.36)
    frase([c2], [["COME STAI?"]], c2 + 0.98)
    frase([c3], [["COME STAI?"]], c4, size=230, giallo=lambda k: (0,))
for forse, fine in (([88.70, 90.00, 91.54, 93.08], 94.40), ([160.70, 162.00, 163.54, 165.08], 166.60)):
    mi = {88.70: 89.12, 90.00: 90.58, 91.54: 92.02, 93.08: 93.56,
          160.70: 161.12, 162.00: 162.56, 163.54: 164.10, 165.08: 165.56}
    od = {88.70: 89.24, 90.00: 90.76, 91.54: 92.24, 93.08: 93.76,
          160.70: 161.22, 162.00: 162.76, 163.54: 164.24, 165.08: 165.78}
    for k, t in enumerate(forse):
        f2 = forse[k + 1] - 0.02 if k + 1 < len(forse) else fine
        m = min(mi[t], od[t] - 0.05)
        frase([t, m, od[t]], [["FORSE"], ["FORSE MI"], ["FORSE MI", "ODIERAI"]], f2, size=190, giallo=lambda j: (1,) if j == 2 else ())
# strofa 2
frase([99.36, 99.92], [["LUCE"], ["LUCE", "E GIRASOLI"]], 100.90, giallo=lambda k: (1,) if k == 1 else ())
frase([134.54, 135.04, 135.60], [["APRILIA"], ["APRILIA", "GIOVANE"], ["APRILIA", "GIOVANE", "PRINCIPE"]], 136.90,
      size=250, giallo=lambda k: (0,))
frase([139.10, 139.94], [["SUI MURI"], ["SUI MURI,", "SUI POSTER"]], 141.00)

# traccia trasparente: immagini con durata, vuoto tra un cartello e l'altro
cues.sort(key=lambda c: c[0])
vuoto = f"{D}/vuoto.png"; Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)).save(vuoto)
fr = lambda t: round(t * FPS)
righe, t = [], 0
for i, (a, b, im) in enumerate(cues):
    p = f"{D}/{i:02d}.png"; im.save(p)
    if fr(a) > t: righe.append((vuoto, fr(a) - t))
    righe.append((p, max(1, fr(b) - fr(a)))); t = fr(b)
righe.append((vuoto, fr(DUR) - t))
with open(f"{D}/lista.txt", "w") as fh:
    for p, n in righe: fh.write(f"file '{p}'\nduration {n / FPS:.6f}\n")
    fh.write(f"file '{vuoto}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{D}/lista.txt",
                "-vf", f"fps={FPS},format=argb", "-t", str(DUR), "-c:v", "qtrle", f"{OUT}/parole.mov"], check=True)
print("ok", len(cues), "cartelli")
