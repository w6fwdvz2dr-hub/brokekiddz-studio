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

    # testata compatta: "RELEASE RADAR" su una riga + edizione in rosso
    y += 10 if not alto else 30
    spaziato(d, (M, y), f"BKBD · EDIZIONE #{ed['numero']}", mono(24, True), ROSSO, 8)
    y += 34
    fg = adatta(d, "RELEASE RADAR", anton, W - 2 * M, 112, 60)  # testata: sotto agli artisti
    d.text((M - 4, y - int(fg.size * 0.20)), "RELEASE RADAR", font=fg, fill=NERO)
    y = d.textbbox((M - 4, y - int(fg.size * 0.20)), "RELEASE RADAR", font=fg)[3] + 22
    d.rectangle([M, y, W - M, y + 5], fill=NERO)
    y += 5 + (44 if alto else 34)

    # le uscite sono le protagoniste: cover grande, artista gigante, titolo grande
    uscite = ed["uscite"][:5]
    fondo = H - (230 if alto else 140)
    n = max(len(uscite), 1)
    gap = 40 if alto else 30
    blocco = int((fondo - y - gap * (n - 1)) / n)
    lato = min(blocco, 470 if alto else 400)
    for u in uscite:
        colore = COLORI[u.get("colore") or VOCI.get(u["artista"].lower(), "bn")]
        c = cover(u, lato, colore)
        img.paste(c, (M, y))
        x = M + lato + 36
        maxw = W - M - x
        nome = u["artista"].upper()
        fa = adatta(d, nome, anton, maxw, int(lato * 0.40), 44)
        ny = y - int(fa.size * 0.17)
        d.text((x, ny), nome, font=fa, fill=NERO)
        ly = d.textbbox((x, ny), nome, font=fa)[3] + 18
        d.rectangle([x, ly, x + 110, ly + 10], fill=colore)
        # titolo traccia: grande, a capo su due righe se serve
        tit = f"«{u['titolo'].lower()}»"
        fsz = max(34, int(lato * 0.13))
        righe = [tit]
        while fsz > 26:
            fm = mono(fsz, True)
            if d.textlength(tit, font=fm) <= maxw:
                righe = [tit]; break
            parole, r1 = tit.split(" "), ""
            for i in range(len(parole), 0, -1):
                if d.textlength(" ".join(parole[:i]), font=fm) <= maxw:
                    r1 = " ".join(parole[:i]); r2 = " ".join(parole[i:]); break
            if r1 and d.textlength(r2, font=fm) <= maxw:
                righe = [r1, r2]; break
            fsz -= 2
        fm = mono(fsz, True)
        ty = ly + 30
        for r in righe:
            d.text((x, ty), r, font=fm, fill=NERO)
            ty += int(fsz * 1.2)
        sy = max(ty + 10, y + lato - 30)
        spaziato(d, (x, sy), stato(u), mono(24, True), SEC, 4)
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
