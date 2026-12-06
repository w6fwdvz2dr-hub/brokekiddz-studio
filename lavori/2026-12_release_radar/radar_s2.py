#!/usr/bin/env python3
"""release radar - identita' "season 2" (linguaggio del post nuova voce ASTAR).

Linguaggio: titolo gigante Anton maiuscolo, etichette maiuscole spaziate,
tag con contorno, filetto sottile, foto in duotone colore voce.
Format radar = l'unico su crema, testi neri, accento rosso.
Bibbia: B* vero (PNG, mai riscritto col font), "broke kiddz" mai in maiuscolo,
2 famiglie (Anton + Space Mono), su crema testo solo nero/rosso/blu.

Uso:  python3 radar_s2.py edizioni/001.json
"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
from radar import (QUI, FONT, NERO, CREMA, ROSSO, COLORI, VOCI, mono, grana, cover)

LOGO = os.path.join(QUI, "..", "..", "brand", "loghi", "BK_B-stella_nero.png")
SEC = "#5C5A55"


def anton(size):
    return ImageFont.truetype(os.path.join(FONT, "Anton-Regular.ttf"), size)


def spaziato(d, xy, txt, font, fill, track):
    """Testo maiuscolo con spaziatura larga; ritorna la larghezza."""
    x, y = xy
    for ch in txt:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + track
    return x - xy[0] - track


def larg_spaziato(d, txt, font, track):
    return sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1)


def adatta(d, txt, font_fn, max_w, start, minimo):
    s = start
    while s > minimo and d.textlength(txt, font=font_fn(s)) > max_w:
        s -= 2
    return font_fn(s)


def stato(u):
    if u.get("stato") == "in arrivo":
        return f"IN ARRIVO · {u['data']}"
    return f"FUORI ORA · {u['data']}" if u.get("data") else "FUORI ORA"


def render(ed, W, H, out):
    img = Image.new("RGB", (W, H), CREMA)
    d = ImageDraw.Draw(img)
    M = 64
    alto = H > 1600
    y = 150 if alto else 58

    # testata: B* vero a sinistra, tag con contorno a destra
    logo = Image.open(LOGO)
    lw = 170
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    img.paste(logo, (M, y), logo)
    ft = mono(24, True)
    tag = "USCITE DELLA SETTIMANA"
    tw = larg_spaziato(d, tag, ft, 5)
    bx0, by0 = W - M - tw - 44, y + 8
    d.rectangle([bx0, by0, W - M, by0 + 62], outline=NERO, width=3)
    spaziato(d, (bx0 + 22, by0 + 14), tag, ft, NERO, 5)
    y += 150

    # etichetta piccola rossa + titolo gigante che esce dal layout
    spaziato(d, (M, y), f"BKBD · EDIZIONE #{ed['numero']}", mono(26, True), ROSSO, 9)
    y += 36
    fg = adatta(d, "RELEASE", anton, W - M + 4, 380 if alto else 300, 200)  # titolo da bordo a bordo
    d.text((M - 8, y - int(fg.size * 0.20)), "RELEASE", font=fg, fill=NERO)
    y += int(fg.size * 0.98)
    d.text((M - 8, y - int(fg.size * 0.20)), "RADAR", font=fg, fill=NERO)
    y += int(fg.size * 1.0) + 34

    # righe uscite
    uscite = ed["uscite"][:5]
    fondo = H - (230 if alto else 140)
    n = max(len(uscite), 1)
    gap = 28
    lato = min(int((fondo - y - gap * (n - 1)) / n), 300 if alto else 210)
    for u in uscite:
        colore = COLORI[u.get("colore") or VOCI.get(u["artista"].lower(), "bn")]
        c = cover(u, lato, colore)
        img.paste(c, (M, y))
        x = M + lato + 34
        maxw = W - M - x
        fa = adatta(d, u["artista"].upper(), anton, maxw, int(lato * 0.42), 40)
        d.text((x, y - int(fa.size * 0.16)), u["artista"].upper(), font=fa, fill=NERO)
        # filetto nel colore della voce sotto il nome (colore mai sul testo, regola crema)
        ly = d.textbbox((x, y - int(fa.size * 0.16)), u["artista"].upper(), font=fa)[3] + 16
        d.rectangle([x, ly, x + 90, ly + 8], fill=colore)
        tit = f"«{u['titolo'].lower()}»"
        fm = adatta(d, tit, lambda s: mono(s, True), maxw, max(30, int(lato * 0.15)), 24)
        d.text((x, ly + 22), tit, font=fm, fill=NERO)
        sy = max(ly + 22 + int(fm.size * 1.35), y + lato - 30)
        spaziato(d, (x, sy), stato(u), mono(22, True), SEC, 4)
        y += lato + gap

    # piede: filetto rosso + riga info maiuscola spaziata
    fy = H - (150 if alto else 90)
    d.rectangle([M, fy - 26, W - M, fy - 23], fill=ROSSO)
    fi = mono(22, True)
    spaziato(d, (M, fy), f"{ed['data']} · APRILIA 41°35'N 12°39'E", fi, NERO, 5)
    dx = "OGNI VENERDÌ"
    spaziato(d, (W - M - larg_spaziato(d, dx, fi, 5), fy), dx, fi, NERO, 5)

    img = grana(img, 6, seed=11)
    img.save(out, quality=95) if out.endswith(".jpg") else img.save(out)
    print("  ->", out)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(QUI, "edizioni", "001.json")
    ed = json.load(open(src))
    os.makedirs(os.path.join(QUI, "output"), exist_ok=True)
    base = os.path.join(QUI, "output", f"radar_s2_{ed['numero']}")
    render(ed, 1080, 1440, base + "_ig.png")
    render(ed, 1080, 1920, base + "_tt.jpg")
