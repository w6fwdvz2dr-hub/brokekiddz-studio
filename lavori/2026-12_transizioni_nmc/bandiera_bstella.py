#!/usr/bin/env python3
"""Transizione CLOD: toglie il simbolo finto disegnato dall'AI sulla bandiera
e ci mette il B* vero (PNG crema, mai ruotato ne' deformato: solo spostato e scalato).

Uso: python3 bandiera_bstella.py <cartella fotogrammi f001.jpg...> <cartella uscita>
"""
import sys, os, glob
import cv2
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(QUI, "..", "..", "brand", "loghi", "BK_B-stella_crema.png")
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)

# traccia del simbolo sulla bandiera (centro in px su 1280x720), letta a mano dai fotogrammi
# (centro x, centro y, bordo alto del simbolo finto)
CHIAVI = {27: (930, 670, 600), 30: (900, 630, 520), 33: (850, 600, 450), 36: (790, 590, 380),
          39: (840, 580, 350), 42: (1060, 600, 340)}
PRIMO, ULTIMO = 27, 42
LARGO = 360          # larghezza del B* in px
ALFA = {40: 0.85, 41: 0.6, 42: 0.35}  # sfuma mentre la camera entra nel telo


def centro(n):
    ks = sorted(CHIAVI)
    if n <= ks[0]:
        return CHIAVI[ks[0]]
    for a, b in zip(ks, ks[1:]):
        if a <= n <= b:
            t = (n - a) / (b - a)
            return tuple(CHIAVI[a][i] + (CHIAVI[b][i] - CHIAVI[a][i]) * t for i in range(3))
    return CHIAVI[ks[-1]]


def maschera_finto(im, cx, cy, top):
    """Il simbolo finto e' bianco-azzurro su telo scuro: blu alto, blu > rosso, intorno scuro."""
    f = im.astype(np.int16)
    b, r = f[..., 0], f[..., 2]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    scuro = cv2.blur(g, (81, 81)) < 125
    m = (((b > 90) & (b - r > 22)) | (g > 140)) & scuro
    m = m.astype(np.uint8)
    zona = np.zeros_like(m)
    x0, x1 = int(max(cx - 300, 0)), int(min(cx + 220, im.shape[1]))
    zona[int(top) - 20:, x0:x1] = 1
    m *= zona
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    # riempi ogni tratto col suo inviluppo: prende anche il nucleo bianco
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    piena = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 200:
            continue
        pts = np.column_stack(np.nonzero(lab == i)[::-1]).astype(np.int32)
        cv2.fillPoly(piena, [cv2.convexHull(pts)], 1)
    m = piena
    return cv2.dilate(m, np.ones((21, 21), np.uint8))


lg = cv2.imread(LOGO, cv2.IMREAD_UNCHANGED)
lh = int(lg.shape[0] * LARGO / lg.shape[1])
lg = cv2.resize(lg, (LARGO, lh), interpolation=cv2.INTER_AREA).astype(np.float32)
rgb, a = lg[..., :3], lg[..., 3:] / 255.0
rgb = cv2.GaussianBlur(rgb, (0, 0), 1.2)   # stesso micro-mosso del video
a = cv2.GaussianBlur(a, (0, 0), 1.2)[..., None]
rgb *= 0.88                                  # crema in ombra, come stampato sul telo

for p in sorted(glob.glob(os.path.join(src, "f*.jpg"))):
    n = int(os.path.basename(p)[1:4])
    im = cv2.imread(p)
    if PRIMO <= n <= ULTIMO:
        cx, cy, top = centro(n)
        m = maschera_finto(im, cx, cy, top)
        if os.environ.get("DEBUG"):
            dbg = im.copy(); dbg[m > 0] = (0, 0, 255)
            cv2.imwrite(os.path.join(dst, "m_" + os.path.basename(p)), dbg)
        im = cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA)
        x0, y0 = int(cx - LARGO / 2), int(cy - lh / 2)
        H, W = im.shape[:2]
        sx0, sy0 = max(-x0, 0), max(-y0, 0)
        sx1, sy1 = min(LARGO, W - x0), min(lh, H - y0)
        if sx1 > sx0 and sy1 > sy0:
            roi = im[y0 + sy0:y0 + sy1, x0 + sx0:x0 + sx1].astype(np.float32)
            aa = a[sy0:sy1, sx0:sx1] * ALFA.get(n, 1.0)
            roi = roi * (1 - aa) + rgb[sy0:sy1, sx0:sx1] * aa
            rumore = np.random.default_rng(n).normal(0, 6, roi.shape[:2])[..., None]
            roi = roi + rumore * aa
            im[y0 + sy0:y0 + sy1, x0 + sx0:x0 + sx1] = np.clip(roi, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(dst, os.path.basename(p)), im, [cv2.IMWRITE_JPEG_QUALITY, 96])
print("ok")
