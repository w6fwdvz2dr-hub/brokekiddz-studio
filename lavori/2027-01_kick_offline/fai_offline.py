"""Schermata offline Kick: base glitch, testi piccoli rifatti in Space Grotesk."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = Path(__file__).parent; S = D/'sorgenti'
a = np.array(Image.open(S/'base_glitch.webp').convert('RGB')).astype(float)

def pulisci(x0, y0, x1, y1, soglia):
    """Toglie i glifi chiari e neutri, ricuce lo sfondo riga per riga (le strisce sono orizzontali)."""
    r = a[y0:y1, x0:x1]
    m = Image.fromarray(((r.min(2) > soglia)*255).astype("uint8"))
    m = np.array(m.filter(ImageFilter.MaxFilter(9))) > 0
    xs = np.arange(x1-x0)
    for y in range(y1-y0):
        if m[y].any() and not m[y].all():
            for c in range(3):
                r[y, m[y], c] = np.interp(xs[m[y]], xs[~m[y]], r[y, ~m[y], c])

pulisci(128, 78, 380, 130, 88)
pulisci(84, 198, 640, 268, 88)
pulisci(660, 962, 1015, 1016, 88)
a[326:450, 110:785] = a[320, 110]          # dentro il riquadro verde
im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)

def f(px, w):
    t = ImageFont.truetype(str(S/'SpaceGrotesk-VF.ttf'), px); t.set_variation_by_axes([w]); return t
def testo(x, base, s, px, w, col, sp=0):
    t = f(px, w)
    if not sp: d.text((x, base), s, font=t, fill=col, anchor='ls'); return x+t.getlength(s)
    for ch in s: d.text((x, base), ch, font=t, fill=col, anchor='ls'); x += t.getlength(ch)+sp
    return x-sp
print(testo(138, 118, 'OFFLINE', 36, 700, '#FFFFFF', 10))
print(testo(94, 248, 'Music, real life & real talk', 46, 500, '#DADDE0'))
print(testo(130, 375, 'BACK SOON', 44, 700, '#0E0E0E'))
print(testo(130, 431, 'FOLLOW SO YOU DON’T MISS IT', 44, 700, '#0E0E0E'))
print(testo(674, 1003, 'kick.com/br0kekiddz', 36, 500, '#FFFFFF'))
im.save(D/'kick_offline_1920x1080.png', optimize=True)
im.save(D/'kick_offline_1920x1080.jpg', quality=94, subsampling=0)
