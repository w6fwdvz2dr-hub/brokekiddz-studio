#!/usr/bin/env python3
"""Logo del muretto freestyle di Aprilia: «04011 SHIT».

Tutto vettoriale (SVG) e poi PNG. Pezzi:
  scritta  - 04011 / SHIT impilati, Bungee, faccia crema, contorno nero, blocco 3D rosso
  palazzi  - i tre palazzi dello schizzo di Debbo, puliti
  san michele - statua di Crocetti (spada in alto, testa del drago, piede sulla roccia), ricalcata da uno stencil
  rondini  - le 5 rondini dello stemma di Aprilia, in volo a cuneo rovesciato
Uso: python3 muretto.py  -> output/*.svg, output/*.png (crema e trasparente)
"""
import os, random
import numpy as np
from PIL import Image
import potrace, cairosvg
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(QUI, "output")
NERO, CREMA, ROSSO, CROMO = "#0E0E0E", "#F3EFE6", "#D02F36", "#B8B8B2"
S = 1200  # lato della tavola


# ---------- scritta ----------
FONT = os.path.join(QUI, "font", "Bungee-Regular.ttf")
_f = TTFont(FONT)
_gs, _cmap, _upm = _f.getGlyphSet(), _f.getBestCmap(), _f["head"].unitsPerEm
_cap = _f["OS/2"].sCapHeight


def riga(testo, larghezza, x, y_base):
    """Path della riga scalata alla larghezza data; ritorna (d, altezza)."""
    adv = sum(_gs[_cmap[ord(c)]].width for c in testo)
    s = larghezza / adv
    pen = SVGPathPen(_gs)
    cx = 0
    for c in testo:
        g = _gs[_cmap[ord(c)]]
        g.draw(TransformPen(pen, (s, 0, 0, -s, x + cx * s, y_base)))
        cx += g.width
    return pen.getCommands(), _cap * s


def scritta(cx, top, larghezza, uid="s"):
    """04011 sopra, SHIT sotto, stessa larghezza. Ritorna (svg, altezza)."""
    x = cx - larghezza / 2
    h1 = _cap * larghezza / sum(_gs[_cmap[ord(c)]].width for c in "04011")
    d1, h1 = riga("04011", larghezza, x, top + h1)
    gap = h1 * 0.16
    h2g = _cap * larghezza / sum(_gs[_cmap[ord(c)]].width for c in "SHIT")
    d2, h2 = riga("SHIT", larghezza, x, top + h1 + gap + h2g)
    d = d1 + " " + d2
    sw = larghezza * 0.022          # contorno
    passo, n = larghezza * 0.0028, 14  # blocco 3D
    off = [(k * passo, k * passo) for k in range(1, n + 1)]
    g = [f'<defs><path id="{uid}" d="{d}"/></defs>']
    for dx, dy in off:
        g.append(f'<use href="#{uid}" transform="translate({dx:.2f},{dy:.2f})" fill="{NERO}" stroke="{NERO}" stroke-width="{2*sw:.1f}" stroke-linejoin="round"/>')
    for dx, dy in off:
        g.append(f'<use href="#{uid}" transform="translate({dx:.2f},{dy:.2f})" fill="{ROSSO}"/>')
    g.append(f'<use href="#{uid}" fill="{NERO}" stroke="{NERO}" stroke-width="{2*sw:.1f}" stroke-linejoin="round"/>')
    g.append(f'<use href="#{uid}" fill="{CREMA}"/>')
    return "\n".join(g), h1 + gap + h2 + n * passo + sw


# ---------- palazzi ----------
def palazzi(cx, base, larghezza):
    """Tre palazzi come nello schizzo: due torri ai lati, uno più basso dietro al centro.
    Disegnati in uno spazio 600x520 e scalati."""
    s = larghezza / 600
    tx, ty = cx - 300 * s, base - 520 * s
    rnd = random.Random(4011)
    sw = 9
    out = [f'<g transform="translate({tx:.1f},{ty:.1f}) scale({s:.4f})" stroke="{NERO}" stroke-width="{sw}" stroke-linejoin="miter">']

    def finestre(x0, y0, x1, y1, cols, fw, fh, gy):
        w = []
        span = x1 - x0
        for r in range(int((y1 - y0) // gy)):
            for c in range(cols):
                fx = x0 + span * (c + 0.5) / cols - fw / 2
                fy = y0 + r * gy
                col = ROSSO if rnd.random() < 0.16 else NERO
                w.append(f'<rect x="{fx:.0f}" y="{fy:.0f}" width="{fw}" height="{fh}" fill="{col}" stroke="none"/>')
        return w

    # centrale (dietro)
    out.append(f'<rect x="205" y="170" width="190" height="350" fill="{CREMA}"/>')
    out.append(f'<rect x="250" y="138" width="56" height="32" fill="{CREMA}"/>')  # vano scala
    out += finestre(215, 200, 385, 500, 3, 26, 34, 58)
    # torre sinistra: fianco + facciata
    out.append(f'<polygon points="20,70 52,48 52,520 20,520" fill="{CROMO}"/>')
    out.append(f'<rect x="52" y="48" width="150" height="472" fill="{CREMA}"/>')
    out.append(f'<line x1="96" y1="48" x2="96" y2="10"/><line x1="86" y1="22" x2="106" y2="22"/>')  # antenna
    out += finestre(52, 80, 202, 500, 2, 30, 40, 64)
    # torre destra: facciata + fianco
    out.append(f'<rect x="398" y="78" width="150" height="442" fill="{CREMA}"/>')
    out.append(f'<polygon points="548,78 580,100 580,520 548,520" fill="{CROMO}"/>')
    out.append(f'<rect x="470" y="52" width="40" height="26" fill="{CREMA}"/>')  # serbatoio
    out += finestre(398, 108, 548, 500, 2, 30, 40, 64)
    # terra
    out.append(f'<line x1="0" y1="520" x2="600" y2="520" stroke-width="{sw*1.4}"/>')
    out.append("</g>")
    return "\n".join(out)


# ---------- rondini ----------
# rondine vista da sotto: ali lunghe a falce tirate indietro, coda a forbice (box 200x140)
RONDINE = ("M100,14 C106,14 109,20 108,30 L107,40 C132,30 172,42 196,80 C168,64 136,60 110,64 "
           "L108,84 L130,140 L100,98 L70,140 L92,84 L90,64 C64,60 32,64 4,80 C28,42 68,30 93,40 "
           "L92,30 C91,20 94,14 100,14 Z")


def rondini(cx, top, larghezza, colore=NERO):
    """5 rondini a cuneo rovesciato (punta in basso), come nello stemma."""
    passo = larghezza / 4.6
    w = passo * 0.82
    s = w / 200
    pos = [(-2, 0), (-1, 0.55), (0, 1.1), (1, 0.55), (2, 0)]
    out = []
    for i, (px, py) in enumerate(pos):
        x = cx + px * passo - 100 * s
        y = top + py * passo * 0.62
        rot = px * 6
        out.append(f'<path d="{RONDINE}" fill="{colore}" transform="translate({x:.1f},{y:.1f}) scale({s:.4f}) rotate({rot},100,70)"/>')
    return "\n".join(out)


# ---------- san michele ----------
def _traccia():
    im = Image.open(os.path.join(QUI, "ref", "san_michele_stencil.png")).convert("RGBA")
    bianco = Image.new("RGBA", im.size, (255, 255, 255, 255))
    im = Image.alpha_composite(bianco, im).convert("L")
    a = np.array(im) < 128
    ys, xs = np.where(a)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    path = potrace.Bitmap(~a).trace(turdsize=12, alphamax=1.0, opttolerance=0.3)
    parti = []
    for curva in path:
        p = curva.start_point
        d = [f"M{p.x:.1f},{p.y:.1f}"]
        for seg in curva.segments:
            if seg.is_corner:
                d.append(f"L{seg.c.x:.1f},{seg.c.y:.1f}L{seg.end_point.x:.1f},{seg.end_point.y:.1f}")
            else:
                d.append(f"C{seg.c1.x:.1f},{seg.c1.y:.1f} {seg.c2.x:.1f},{seg.c2.y:.1f} {seg.end_point.x:.1f},{seg.end_point.y:.1f}")
        d.append("Z")
        parti.append("".join(d))
    return " ".join(parti), a.shape[1], a.shape[0]


SM_D, SM_W, SM_H = _traccia()


def san_michele(cx, top, altezza, alone=True):
    s = altezza / SM_H
    x = cx - SM_W * s / 2
    t = f'translate({x:.1f},{top:.1f}) scale({s:.4f})'
    out = [f'<defs><path id="sm" d="{SM_D}" fill-rule="evenodd"/></defs>']
    if alone:  # bordo crema: lo stacca da quello che ha dietro
        out.append(f'<use href="#sm" transform="{t}" fill="{CREMA}" stroke="{CREMA}" stroke-width="{18/s:.1f}" stroke-linejoin="round"/>')
    out.append(f'<use href="#sm" transform="{t}" fill="{NERO}"/>')
    return "\n".join(out)


# ---------- tavole ----------
def tavola(nome, corpo):
    for sfondo in ("crema", "trasparente"):
        bg = f'<rect width="{S}" height="{S}" fill="{CREMA}"/>' if sfondo == "crema" else ""
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'width="{S}" height="{S}" viewBox="0 0 {S} {S}">{bg}{corpo}</svg>')
        base = os.path.join(OUT, f"{nome}_{sfondo}")
        if sfondo == "crema":
            open(base.replace("_crema", "") + ".svg", "w").write(
                svg.replace(f'<rect width="{S}" height="{S}" fill="{CREMA}"/>', ""))
        cairosvg.svg2png(bytestring=svg.encode(), write_to=base + ".png", output_width=2400, output_height=2400)
    print("ok", nome)


def main():
    os.makedirs(OUT, exist_ok=True)
    c = S / 2
    # 1 solo scritta
    t, h = scritta(c, 0, 900)
    tavola("01_scritta", f'<g transform="translate(0,{(S-h)/2:.0f})">{t}</g>')
    # 2 solo palazzi
    tavola("02_palazzi", palazzi(c, 1000, 820))
    # 3 palazzi + scritta (la scritta morde la base, come nello schizzo)
    t, h = scritta(c, 0, 860, "s3")
    tavola("03_palazzi_scritta", palazzi(c, 820, 760) + f'<g transform="translate(0,{S-h-90:.0f})">{t}</g>')
    # 4 solo san michele
    tavola("04_san_michele", san_michele(c, 90, 1020, alone=False))
    # 5 san michele + scritta: la roccia poggia sulla scritta
    t, h = scritta(c, 0, 760, "s5")
    ty = S - h - 60
    tavola("05_san_michele_scritta", san_michele(c, 40, ty + 40 - 40, alone=False) + f'<g transform="translate(0,{ty:.0f})">{t}</g>')
    # 6 san michele + palazzi + scritta: le torri ai lati, il santo al centro
    t, h = scritta(c, 0, 760, "s6")
    ty = S - h - 60
    tavola("06_san_michele_palazzi_scritta",
           palazzi(c, ty + 60, min(1000, (ty + 60 - 30) * 600 / 520)) + san_michele(c, 30, ty + 40 - 30) + f'<g transform="translate(0,{ty:.0f})">{t}</g>')
    # 7 palazzi + rondini + scritta
    t, h = scritta(c, 0, 860, "s7")
    tavola("07_palazzi_rondini_scritta",
           rondini(c, 70, 620) + palazzi(c, 860, 700) + f'<g transform="translate(0,{S-h-70:.0f})">{t}</g>')
    # 8 palazzi + rondini (senza scritta)
    tavola("08_palazzi_rondini", rondini(c, 110, 700) + palazzi(c, 1060, 760))


if __name__ == "__main__":
    main()
