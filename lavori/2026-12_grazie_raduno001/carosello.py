#!/usr/bin/env python3
"""Carosello ringraziamenti raduno 001 - IG 1080x1440, linguaggio season 2.
Post = fondo nero. Anton (titoli) + Space Mono (info). B* vero da PNG. Grana.
Foto: fotogrammi 1280x720 in foto/ (scaricati dal Drive, cartella vlog).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "2026-12_release_radar"))
from radar import mono, grana, NERO, CREMA, ROSSO, CROMO  # noqa: E402
from radar_s2 import anton, spaziato, larg_spaziato  # noqa: E402

FOTO = os.path.join(QUI, "foto")
OUT = os.path.join(QUI, "output")
LOGO = os.path.join(QUI, "..", "..", "brand", "loghi", "BK_B-stella_crema.png")
W, H, M = 1080, 1440, 64


def taglio(nome, cx=0.5):
    """Ritaglio 3:4 dal fotogramma 16:9, centrato su cx (0-1)."""
    im = ImageOps.exif_transpose(Image.open(os.path.join(FOTO, nome))).convert("RGB")
    w, h = im.size
    cw = int(h * 3 / 4)
    x0 = int(min(max(cx * w - cw / 2, 0), w - cw))
    return im.crop((x0, 0, x0 + cw, h)).resize((W, H), Image.LANCZOS)


def sfuma(img, da=0.55, forza=0.92):
    """Sfumatura verso il nero in basso, per leggere i testi senza coprire i volti."""
    a = np.asarray(img).astype(np.float32)
    y = np.linspace(0, 1, H)[:, None, None]
    k = np.clip((y - da) / (1 - da), 0, 1) ** 1.4 * forza
    nero = np.array([14, 14, 14], np.float32)
    return Image.fromarray((a * (1 - k) + nero * k).astype(np.uint8))


def logo(img, lw=150, pos="tr"):
    lg = Image.open(LOGO)
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    x = W - M - lw if pos == "tr" else M
    img.paste(lg, (x, M), lg)


def piede(d, n, tot):
    fi = mono(22, True)
    spaziato(d, (M, H - 84), "RADUNO 001 · PARCO CALIGOLA · 28.11", fi, CREMA, 5)
    t = f"{n}/{tot}"
    spaziato(d, (W - M - larg_spaziato(d, t, fi, 5), H - 84), t, fi, CROMO, 5)
    d.rectangle([M, H - 110, W - M, H - 107], fill=ROSSO)


def tag(d, txt, x, y):
    ft = mono(24, True)
    tw = larg_spaziato(d, txt, ft, 6)
    d.rectangle([x, y, x + tw + 44, y + 60], outline=CREMA, width=3)
    spaziato(d, (x + 22, y + 13), txt, ft, CREMA, 6)


def slide_foto(nome, cx, n, tot, titolo=None, sotto=None):
    img = sfuma(taglio(nome, cx), 0.58 if titolo else 0.80)
    d = ImageDraw.Draw(img)
    logo(img)
    if titolo:
        fg = anton(230)
        ty = H - 150 - int(fg.size * 1.05)
        if sotto:
            ty -= 60
            spaziato(d, (M, H - 190), sotto, mono(26, True), CREMA, 6)
        d.text((M - 6, ty - int(fg.size * 0.18)), titolo, font=fg, fill=CREMA)
    piede(d, n, tot)
    return img


def slide_finale(n, tot):
    img = Image.new("RGB", (W, H), NERO)
    d = ImageDraw.Draw(img)
    lg = Image.open(LOGO)
    lw = 520
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    img.paste(lg, ((W - lw) // 2, 300), lg)
    fg = anton(250)
    for i, r in enumerate(["GRAZIE", "APRILIA."]):
        tw = d.textlength(r, font=fg)
        d.text(((W - tw) / 2, 620 + i * 255 - int(fg.size * 0.18)), r, font=fg, fill=CREMA)
    m = "SOGNA OGGI, PAGA DOMANI"
    fm = mono(26, True)
    spaziato(d, ((W - larg_spaziato(d, m, fm, 7)) / 2, 1180), m, fm, ROSSO, 7)
    piede(d, n, tot)
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    piano = [
        ("f03.jpg", 0.43, "GRAZIE", "ERAVATE PIÙ DI 100."),
        ("f05.jpg", 0.45, None, None),
        ("f10.jpg", 0.48, None, None),
        ("f16.jpg", 0.55, None, None),
        ("f20.jpg", 0.45, None, None),
        ("f18.jpg", 0.58, None, None),
    ]
    tot = len(piano) + 1
    for i, (f, cx, t, s) in enumerate(piano, 1):
        im = slide_foto(f, cx, i, tot, t, s)
        if i == 1:
            tag(ImageDraw.Draw(im), "BKBD", M, M + 10)
        grana(im, 7, seed=i).save(os.path.join(OUT, f"grazie_{i:02d}.png"))
    grana(slide_finale(tot, tot), 6, seed=99).save(os.path.join(OUT, f"grazie_{tot:02d}.png"))
    print("ok")
