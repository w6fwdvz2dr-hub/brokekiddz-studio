"""Aggiunge alla Bibbia la sezione 18 "branding live". Uso: script.py bibbia_originale.pdf uscita.pdf
Le pagine esistenti restano identiche, tranne la riga 18 nell'indice."""
import io, sys
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor as H
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
src, out = sys.argv[1:3]
IMG = Path(__file__).parents[1]/'2027-01_kick_offline/kick_offline_1920x1080.jpg'
for n, f in dict(T='DejaVuSans-Bold', M='DejaVuSansMono', B='DejaVuSansMono-Bold').items():
    pdfmetrics.registerFont(TTFont(n, f'/usr/share/fonts/truetype/dejavu/{f}.ttf'))
W, A = 595.2756, 841.8898
NERO, CREMA, ROSSO, GRIGIO, LINEA = map(H, ('#0E0E0E', '#F3EFE6', '#D02F36', '#A3A19B', '#3C3C3A'))
r = PdfReader(src)
assert len(r.pages) == 19, 'la sezione 18 c\'è già?'

def pdf(fn):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(W, A)); fn(c); c.save(); b.seek(0); return PdfReader(b).pages[0]
def indice(c):
    c.setFillColor(NERO); c.setFont('M', 12); c.drawString(48, 299.89, '18  Branding live')
def pagina(c):
    def t(x, yy, s, f='M', p=10, col=CREMA):
        assert x+pdfmetrics.stringWidth(s, f, p) <= W-47, s
        c.setFillColor(col); c.setFont(f, p); c.drawString(x, yy, s)
    c.setFillColor(NERO); c.rect(0, 0, W, A, stroke=0, fill=1)
    t(48, 24, 'BROKE KIDDZ · BIGG DREAMZ · BRAND BIBLE v1.1', p=8, col=GRIGIO)
    t(537.6428, 24, '20', p=8, col=GRIGIO)
    t(48, 795.89, '18', 'B', 9, GRIGIO); t(48, 753.89, 'branding live', 'T', 34)
    for i, s in enumerate(('Lo stile delle dirette streaming su Kick. Vale solo lì: post, cover, merch ed',
                           'eventi seguono il resto della bible.')): t(48, 721.89-15*i, s)
    iw = W-96; ih = iw*9/16; c.drawImage(str(IMG), 48, 690-ih, iw, ih)
    yy = 690-ih-14; t(48, yy, 'schermata offline · 1920×1080 · kick.com/br0kekiddz', p=8.5, col=GRIGIO)
    yy -= 62; cw = (iw-24)/4
    for i, (h, n, u) in enumerate((('#53FC18', 'verde live', 'cornice, riquadro'), ('#0C081C', 'notte', 'fondo'),
                                   ('#1CACB9', 'ciano glitch', 'solo strisce'), ('#B629A8', 'magenta glitch', 'strisce, luce'))):
        x = 48+i*(cw+8); c.setFillColor(H(h)); c.setStrokeColor(LINEA); c.rect(x, yy, cw, 46, stroke=1, fill=1)
        t(x, yy-14, n, 'B', 9); t(x, yy-26, h, p=8.5, col=GRIGIO); t(x, yy-37, u, p=8.5, col=GRIGIO)
    yy -= 62
    for k, righe_ in (('SFONDO', ('strisce glitch orizzontali e scanline sul fondo notte',)),
                      ('CORNICE', ('verde live, sottile, su tutto il bordo',)),
                      ('TITOLO', ('BRØKE KIDDZ gigante in Anton bianco, in basso a sinistra;', 'sotto, BIGG DREÄMZ in Anton verde live')),
                      ('TESTI', ('Space Grotesk 500/700, in inglese',)),
                      ('MESSAGGIO', ('nero in maiuscolo dentro un riquadro verde live',)),
                      ('PERSONAGGIO', ('la stella col lecca-lecca e la maglia B★, a destra,', 'seduta sul titolo'))):
        t(48, yy, k, 'B', 9, ROSSO)
        for s in righe_: t(150, yy, s, p=9.5); yy -= 13
        yy -= 5
    yy -= 4; c.setFillColor(LINEA); c.rect(48, yy+10, iw, .8, stroke=0, fill=1); yy -= 8
    t(48, yy, 'ECCEZIONI, SOLO NELLE LIVE', 'B', 8.5, ROSSO)
    for s in ('Qui si possono usare BRØKE KIDDZ e BIGG DREÄMZ come scritta, il bianco puro,',
              'il verde live, il glitch e Space Grotesk. Il B★ segue sempre le regole del logo.'):
        yy -= 14; t(48, yy, s, p=9.5)
    print('fondo testo', yy); assert yy > 42

w = PdfWriter(clone_from=r)
w.pages[1].merge_page(pdf(indice)); w.add_page(pdf(pagina)); w.write(out)
