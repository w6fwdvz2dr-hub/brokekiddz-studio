#!/usr/bin/env python3
"""Pack da mandare: PDF di presentazione + zip con SVG e PNG."""
import os, zipfile, textwrap
from PIL import Image, ImageDraw, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(QUI, "output")
BF = os.path.join(QUI, "..", "..", "brand", "font")
W, H = 2000, 1414
NERO, CREMA, ROSSO, CROMO = (14, 14, 14), (243, 239, 230), (208, 47, 54), (184, 184, 178)
tit = lambda s: ImageFont.truetype(os.path.join(QUI, "font", "Bungee-Regular.ttf"), s)
mono = lambda s, b=False: ImageFont.truetype(os.path.join(BF, "SpaceMono-Bold.ttf" if b else "SpaceMono-Regular.ttf"), s)

VERSIONI = [
    ("01_scritta", "SOLO SCRITTA", "04011 sopra, SHIT sotto, stessa larghezza, come nello schizzo. "
     "04011 è il CAP di Aprilia. Lettere urban ma pulite (Bungee, nato per le insegne di strada): "
     "faccia crema, contorno nero spesso, spessore 3D rosso."),
    ("02_palazzi", "SOLO PALAZZI", "I tre palazzi dello schizzo, ridisegnati puliti: due torri ai lati, "
     "uno più basso dietro al centro. Finestre a griglia, qualcuna accesa in rosso. Antenna e serbatoio sui tetti."),
    ("03_palazzi_scritta", "PALAZZI + SCRITTA", "La versione dello schizzo: la scritta copre la base dei palazzi."),
    ("04_san_michele", "SOLO SAN MICHELE", "San Michele Arcangelo, patrono di Aprilia. La statua in piazza Roma è di "
     "Venanzo Crocetti (bronzo, 1936): in armatura, col mantello, ha appena abbattuto il drago e ne tiene in mano "
     "la testa. Qui: spada alzata, testa del drago nell'altra mano, piede sulla roccia col drago. "
     "Disegno in stile stencil, non ancora copiato dalla statua vera: con una foto si rifà fedele."),
    ("05_san_michele_scritta", "SAN MICHELE + SCRITTA", "Il santo sta in piedi sopra la scritta, come su un piedistallo."),
    ("06_san_michele_palazzi_scritta", "SAN MICHELE + PALAZZI + SCRITTA", "La versione completa: le torri ai lati, "
     "il santo al centro, la scritta sotto."),
    ("07_palazzi_rondini_scritta", "PALAZZI + RONDINI + SCRITTA", "Le 5 rondini dello stemma di Aprilia: nere, in volo, "
     "a V con la punta in basso, come nello stemma."),
    ("08_palazzi_rondini", "PALAZZI + RONDINI", "Come la precedente, senza scritta."),
]


def testo(d, xy, s, f, fill, larg):
    x, y = xy
    for par in s.split("\n"):
        for r in textwrap.wrap(par, larg):
            d.text((x, y), r, font=f, fill=fill)
            y += int(f.size * 1.5)
        y += int(f.size * 0.6)
    return y


def pagina():
    im = Image.new("RGB", (W, H), NERO)
    return im, ImageDraw.Draw(im)


def main():
    pag = []
    # copertina
    im, d = pagina()
    logo = Image.open(os.path.join(OUT, "06_san_michele_palazzi_scritta_trasparente.png")).convert("RGBA").resize((1200, 1200))
    fondo = Image.new("RGBA", (1200, 1200), CREMA + (255,))
    fondo.alpha_composite(logo)
    im.paste(fondo.convert("RGB"), (W - 1200 - 107, 107))
    d.text((110, 140), "04011", font=tit(150), fill=CREMA)
    d.text((110, 300), "SHIT", font=tit(150), fill=CREMA)
    d.rectangle([110, 500, 560, 508], fill=ROSSO)
    testo(d, (110, 560), "Logo del muretto freestyle\nAprilia\n\nProposta · 8 versioni", mono(34), CREMA, 30)
    pag.append(im)
    # concetti
    im, d = pagina()
    d.text((110, 110), "L'IDEA", font=tit(90), fill=CREMA)
    d.rectangle([110, 240, 560, 248], fill=ROSSO)
    y = 300
    for t, s in [
        ("LA BASE", "Si parte dallo schizzo dei tre palazzi con la scritta 04011 SHIT e dalla versione fatta con l'AI, "
                    "troppo carica. Qui è tutto ridisegnato più urban e più pulito, in vettoriale: si stampa, "
                    "si taglia in adesivo, si riporta a stencil sul muro a qualsiasi misura."),
        ("04011", "Il CAP di Aprilia."),
        ("I PALAZZI", "I tre palazzi dello schizzo: due torri ai lati e uno più basso dietro al centro."),
        ("SAN MICHELE", "Il patrono della città. La statua di Crocetti in piazza Roma: armatura, mantello, "
                        "ha appena abbattuto il drago e ne tiene in mano la testa."),
        ("LE RONDINI", "Le 5 rondini nere dello stemma di Aprilia, in volo a V."),
        ("I COLORI", "Nero, crema e rosso, più un grigio per i fianchi dei palazzi."),
    ]:
        d.text((110, y), t, font=mono(34, True), fill=ROSSO)
        y = testo(d, (110, y + 52), s, mono(30), CREMA, 100) + 18
    pag.append(im)
    # una pagina per versione
    for n, (f, t, s) in enumerate(VERSIONI, 1):
        im, d = pagina()
        lg = Image.open(os.path.join(OUT, f + "_crema.png")).convert("RGB").resize((1200, 1200))
        im.paste(lg, (107, 107))
        x = 1400
        d.text((x, 130), f"{n:02d}", font=tit(120), fill=ROSSO)
        y = testo(d, (x, 320), t, mono(38, True), CREMA, 24)
        testo(d, (x, y + 30), s, mono(27), CREMA, 34)
        pag.append(im)
    # file
    im, d = pagina()
    d.text((110, 110), "I FILE", font=tit(90), fill=CREMA)
    d.rectangle([110, 240, 560, 248], fill=ROSSO)
    testo(d, (110, 300),
          "Per ogni versione:\n"
          "· SVG vettoriale: stampa, adesivi, stencil, qualsiasi misura senza perdere qualità\n"
          "· PNG 2400×2400 su fondo crema\n"
          "· PNG 2400×2400 trasparente, da mettere su foto, magliette, post\n\n"
          "Colori: nero #0E0E0E · crema #F3EFE6 · rosso #D02F36 · grigio #B8B8B2\n"
          "Font della scritta: Bungee (Google Fonts, gratuito)\n\n"
          "Da fare: scegliere la versione principale. Con una foto della statua in piazza Roma "
          "San Michele si rifà fedele all'originale.", mono(32), CREMA, 90)
    pag.append(im)
    pdf = os.path.join(OUT, "04011_SHIT_logo_muretto.pdf")
    pag[0].save(pdf, save_all=True, append_images=pag[1:], resolution=150)
    # zip
    z = os.path.join(OUT, "04011_SHIT_logo_pack.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(pdf, "04011_SHIT_logo_muretto.pdf")
        for f, _, _ in VERSIONI:
            zf.write(os.path.join(OUT, f + ".svg"), f"SVG/{f}.svg")
            zf.write(os.path.join(OUT, f + "_crema.png"), f"PNG_crema/{f}.png")
            zf.write(os.path.join(OUT, f + "_trasparente.png"), f"PNG_trasparente/{f}.png")
    print(pdf, os.path.getsize(pdf) // 1024, "KB")
    print(z, os.path.getsize(z) // 1024, "KB")


if __name__ == "__main__":
    main()
