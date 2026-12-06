#!/usr/bin/env python3
"""release radar broke kiddz: grafica fissa (IG 1080x1440 PNG, TikTok 1080x1920 JPG).

Uso:  python3 radar.py edizioni/001.json
Ogni edizione e' un JSON con numero, data e lista uscite (vedi edizioni/001.json).
Contesto Bibbia: "uscite / label" -> fondo nero, accento = colore della voce.
Font: Unbounded (titoli) + Space Mono (info). Grana sul fotografico.
"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(QUI, "..", ".."))
FONT = os.path.join(ROOT, "brand", "font")
LOGHI = os.path.join(ROOT, "brand", "loghi")

NERO, CREMA, ROSSO, CROMO = "#0E0E0E", "#F3EFE6", "#D02F36", "#B8B8B2"
COLORI = {"verde": "#49C33C", "viola": "#C96CE8", "teal": "#24A0B9", "blu": "#5859DC",
          "giallo": "#E9F51B", "arancio": "#F17522", "rosso": ROSSO, "bn": CREMA}
VOCI = {"dearwave": "giallo", "cousins": "verde", "skunk": "viola", "clod": "teal",
        "ace savoia": "blu", "pit": "rosso", "debbo": "rosso", "ketius": "verde",
        "toymala": "bn", "safe": "blu", "marano": "blu", "magnoebbasta": "arancio"}


def unb(size, wght=700):
    f = ImageFont.truetype(os.path.join(FONT, "Unbounded-VF.ttf"), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def mono(size, bold=False):
    return ImageFont.truetype(os.path.join(FONT, "SpaceMono-Bold.ttf" if bold else "SpaceMono-Regular.ttf"), size)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def grana(img, forza=10, seed=7):
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    n = rng.normal(0, forza, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def duotone(img, colore):
    """Cover in duotone nero -> colore della voce (regola: un colore per uscita)."""
    g = np.asarray(img.convert("L")).astype(np.float32) / 255.0
    g = np.clip((g - 0.08) / 0.84, 0, 1)[..., None]
    a, b = np.array(hexrgb(NERO), np.float32), np.array(hexrgb(colore), np.float32)
    return Image.fromarray((a + (b - a) * g).astype(np.uint8))


def cover(uscita, lato, colore):
    p = uscita.get("cover")
    if p:
        p = p if os.path.isabs(p) else os.path.join(QUI, p)
    if p and os.path.exists(p):
        im = Image.open(p).convert("RGB")
        w, h = im.size
        s = min(w, h)
        im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((lato, lato), Image.LANCZOS)
        if uscita.get("duotone"):
            im = duotone(im, colore)
        return grana(im, 9)
    # anteprima senza cover: campo pieno nel colore della voce, segnalato in console
    print(f"  ! manca la cover di «{uscita['titolo']}»: anteprima a tinta unita")
    return grana(Image.new("RGB", (lato, lato), colore), 14)


def testo_stretto(draw, txt, font_fn, max_w, start, minimo):
    s = start
    while s > minimo and draw.textlength(txt, font=font_fn(s)) > max_w:
        s -= 2
    return font_fn(s)


def stato(u):
    if u.get("stato") == "in arrivo":
        return f"in arrivo · {u['data']}"
    return f"fuori ora · {u['data']}" if u.get("data") else "fuori ora"


# Temi di stagione. Season 1: radar = l'unico format su crema, testi neri.
# Sul crema la Bibbia ammette testo solo nero, rosso o blu: il colore della voce
# va sulla cover e sulla barra, non sul testo.
TEMI = {
    "crema": {"fondo": CREMA, "testo": NERO, "sec": "#5C5A55", "logo": "BK_B-stella_nero.png", "nome_colore": False},
    "nero": {"fondo": NERO, "testo": CREMA, "sec": CROMO, "logo": "BK_B-stella_crema.png", "nome_colore": True},
}


def render(ed, W, H, out):
    T = TEMI[ed.get("tema", "crema")]
    img = Image.new("RGB", (W, H), T["fondo"])
    d = ImageDraw.Draw(img)
    M = 64
    alto = H > 1600  # versione 9:16
    y = 150 if alto else 64  # TikTok: lascia libera la fascia alta dell'interfaccia

    # testata
    d.text((M, y), "BKBD · USCITE DELLA SETTIMANA", font=mono(24, True), fill=T["sec"])
    logo = Image.open(os.path.join(LOGHI, T["logo"]))
    lw = 190
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    img.paste(logo, (W - M - lw, y - 18), logo)

    # titolo gigante che esce dal layout
    y += 70
    ft = unb(250 if not alto else 270, 800)
    d.text((M - 14, y), "release", font=ft, fill=T["testo"])
    y += int(ft.size * 0.98)
    d.text((M - 14, y), "radar", font=ft, fill=T["testo"])
    y += int(ft.size * 1.12)

    # numero edizione in rosso (unico accento rosso), poi data e coordinate
    fn = unb(44, 700)
    num = f"#{ed['numero']}"
    d.text((M, y - 10), num, font=fn, fill=ROSSO)
    nx = M + d.textlength(num, font=fn) + 22
    d.text((nx, y), f"{ed['data']} · aprilia 41°35'N 12°39'E", font=mono(26), fill=T["testo"])
    y += 58
    d.line([(M, y), (W - M, y)], fill=T["testo"], width=3)
    y += 34

    # righe uscite
    uscite = ed["uscite"][:5]  # massimo 5 per grafica: oltre, fai un carosello
    if len(ed["uscite"]) > 5:
        print("  ! piu di 5 uscite: in grafica vanno le prime 5")
    fondo = H - (210 if alto else 120)
    spazio = fondo - y
    n = max(len(uscite), 1)
    gap = 26
    riga = min(int((spazio - gap * (n - 1)) / n), 330 if alto else 250)
    lato = riga
    for u in uscite:
        colore = COLORI[u.get("colore") or VOCI.get(u["artista"].lower(), "bn")]
        c = cover(u, lato, colore)
        img.paste(c, (M, y))
        d.rectangle([M, y, M + lato - 1, y + lato - 1], outline=colore, width=4)
        if not T["nome_colore"]:
            d.rectangle([M + lato + 18, y, M + lato + 30, y + lato - 1], fill=colore)
        x = M + lato + (52 if not T["nome_colore"] else 34)
        maxw = W - M - x
        fa = testo_stretto(d, u["artista"].lower(), lambda s: unb(s, 700), maxw, int(lato * 0.30), 30)
        d.text((x, y + int(lato * 0.04)), u["artista"].lower(), font=fa, fill=colore if T["nome_colore"] else T["testo"])
        tit = f"«{u['titolo'].lower()}»"
        fm = testo_stretto(d, tit, lambda s: mono(s, True), maxw, max(28, int(lato * 0.17)), 24)
        d.text((x, y + int(lato * 0.46)), tit, font=fm, fill=T["testo"])
        info = stato(u) + (f" · {u['extra']}" if u.get("extra") else "")
        d.text((x, y + int(lato * 0.72)), info, font=mono(max(22, int(lato * 0.10))), fill=T["sec"])
        y += riga + gap

    # piede
    fy = H - (150 if alto else 84)
    d.line([(M, fy - 22), (W - M, fy - 22)], fill=T["testo"], width=1)
    d.text((M, fy), "broke kiddz · bigg dreamz", font=mono(24, True), fill=T["testo"])
    piede = "ogni venerdì · manda la tua uscita in dm"
    d.text((W - M - d.textlength(piede, font=mono(22)), fy + 2), piede, font=mono(22), fill=T["sec"])

    img = grana(img, 6, seed=11)
    if out.endswith(".jpg"):
        img.save(out, quality=95)
    else:
        img.save(out)
    print("  ->", out)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(QUI, "edizioni", "001.json")
    ed = json.load(open(src))
    os.makedirs(os.path.join(QUI, "output"), exist_ok=True)
    base = os.path.join(QUI, "output", f"radar_{ed['numero']}")
    render(ed, 1080, 1440, base + "_ig.png")
    render(ed, 1080, 1920, base + "_tt.jpg")
