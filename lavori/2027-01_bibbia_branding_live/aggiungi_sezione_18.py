"""Aggiunge alla Bibbia la sezione 18 "branding live". Uso: script.py bibbia_originale.pdf uscita.pdf
Le pagine esistenti restano identiche, tranne la riga 18 nell'indice. Le emote entrano come sono, senza ritocchi."""
import io, sys
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor as H
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image
src, out = sys.argv[1:3]
EM = Path(__file__).parents[2]/'brand/live_kick'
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
def t(c, x, yy, s, f='M', p=10, col=CREMA):
    assert x+pdfmetrics.stringWidth(s, f, p) <= W-47, s
    c.setFillColor(col); c.setFont(f, p); c.drawString(x, yy, s)
def base(c, pag, intro, titolo):
    c.setFillColor(NERO); c.rect(0, 0, W, A, stroke=0, fill=1)
    t(c, 48, 24, 'BROKE KIDDZ · BIGG DREAMZ · BRAND BIBLE v1.1', p=8, col=GRIGIO)
    t(c, 537.6428, 24, pag, p=8, col=GRIGIO)
    t(c, 48, 795.89, '18', 'B', 9, GRIGIO); t(c, 48, 753.89, titolo, 'T', 34)
    for i, s in enumerate(intro): t(c, 48, 721.89-15*i, s)
def regole(c, yy, voci):
    for k, rr in voci:
        t(c, 48, yy, k, 'B', 9, ROSSO)
        for s in rr: t(c, 150, yy, s, p=9.5); yy -= 13
        yy -= 4
    return yy
def quadro(f, x, y, w, c):
    a, b = Image.open(EM/f).size; h = w*b/a; c.drawImage(ImageReader(Image.open(EM/f).convert('RGB')), x, y-h, w, h)
    c.setStrokeColor(LINEA); c.rect(x, y-h, w, h, stroke=1, fill=0); return y-h
def canale(c):
    base(c, '20', ('Lo stile delle dirette su Kick: nero e crema, con le linee che si allargano', 'dal B★. Le emote sono nella pagina dopo.'), 'branding live')
    iw = W-96
    y = quadro('schermata_base.webp', 48, 690, iw, c); t(c, 48, y-13, 'schermata base · 1920×1080', p=8.5, col=GRIGIO)
    y = quadro('banner.webp', 48, y-26, iw, c); t(c, 48, y-13, 'banner', p=8.5, col=GRIGIO)
    y -= 28; q = 150
    quadro('avatar.png', 48, y, q, c); t(c, 48, y-q-13, 'avatar', p=8.5, col=GRIGIO)
    c.setFillColor(CREMA); c.rect(210, y-q, q, q, stroke=0, fill=1)
    a, b = Image.open(EM/'pg_stella.png').size; h = q-12; c.drawImage(str(EM/'pg_stella.png'), 210+(q-h*a/b)/2, y-q+6, h*a/b, h, mask='auto')
    t(c, 210, y-q-13, 'PG stella', p=8.5, col=GRIGIO)
    for i, (h, u) in enumerate((('#0B0A09', 'nero live'), ('#F3EEE3', 'crema'), ('#686661', 'linee'))):
        yy = y-34-i*56; c.setFillColor(H(h)); c.setStrokeColor(LINEA); c.rect(374, yy, 50, 34, stroke=1, fill=1)
        t(c, 434, yy+20, u, 'B', 9); t(c, 434, yy+7, h, p=8.5, col=GRIGIO)
def emote(c):
    base(c, '21', ('Le emote della chat. Tratto spesso e bordo crema come l\'avatar, ma a colori:', 'così si distinguono al volo.'), 'branding live: emote')
    nomi = (('K01_testa_36', 'testa'), ('K02_angelo_72', 'angelo'), ('K03_fiore_viola_36', 'fiore viola'),
            ('K04_diamante_36', 'diamante'), ('K05_bicchiere_36', 'bicchiere BK'), ('K06_denti_36', 'denti'))
    iw = W-96; cw = iw/3; L = 104
    for i, (f, n) in enumerate(nomi):
        x = 48+(i%3)*cw; y0 = 570-(i//3)*146
        c.drawImage(str(EM/(f+'.png')), x, y0, L, L, mask='auto'); t(c, x, y0-14, f[:3], 'B', 9, ROSSO); t(c, x+26, y0-14, n, 'B', 9)
    yy = 366; t(c, 48, yy, 'IN CHAT', 'B', 9, GRIGIO)
    for k, (col, x0) in enumerate((('#0E0E0E', 120), ('#F3EFE6', 340))):
        c.setFillColor(H(col)); c.setStrokeColor(LINEA); c.rect(x0, yy-14, 207, 36, stroke=1, fill=1)
        for i, (f, _) in enumerate(nomi): c.drawImage(str(EM/(f+'.png')), x0+10+i*32, yy-10, 27, 27, mask='auto')
    yy = 290; n = 7; g = 6; sw = (iw-g*(n-1))/n
    for i, (h, u) in enumerate((('#0B0A09', 'contorno'), ('#F3EEE3', 'bordo'), ('#FFC21A', 'oro'), ('#8FD6FF', 'celeste'),
                                ('#2FB0FF', 'blu'), ('#8B2CF5', 'viola'), ('#4FD02C', 'verde'))):
        x = 48+i*(sw+g); c.setFillColor(H(h)); c.setStrokeColor(LINEA); c.rect(x, yy, sw, 30, stroke=1, fill=1)
        t(c, x, yy-12, u, 'B', 8.5); t(c, x, yy-23, h, p=8.5, col=GRIGIO)
    yy -= 48
    for k, rr in (('CONTORNO', ('nero e spesso, tipo sticker: si legge anche a 36 px',)),
                  ('COLORI', ('pieni e accesi, con poche ombre nette',)),
                  ('SEGNI', ('ghigno coi denti in vista e un dente colorato, quasi', 'sempre d\'oro; dado, stella a 4 punte')),
                  ('MISURE', ('36 e 72 px, PNG trasparente',))):
        t(c, 48, yy, k, 'B', 9, ROSSO)
        for s in rr: t(c, 150, yy, s, p=9.5); yy -= 13
        yy -= 4
    c.setFillColor(LINEA); c.rect(48, yy+6, iw, .8, stroke=0, fill=1); yy -= 10
    t(c, 48, yy, 'ECCEZIONI, SOLO NELLE LIVE', 'B', 8.5, ROSSO)
    for s in ('Questi colori, il bianco puro, la stella a 4 punte, le scritte con Ø e Ä, il',
              'B★ bianco col bordo nero. Le emote non sono loghi.'):
        yy -= 14; t(c, 48, yy, s, p=9.5)
    print('fondo testo', yy); assert yy > 42

w = PdfWriter(clone_from=r)
w.pages[1].merge_page(pdf(indice)); w.add_page(pdf(canale)); w.add_page(pdf(emote)); w.write(out)
