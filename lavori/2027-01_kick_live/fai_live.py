"""Schermate live Kick (inizio, pausa, fine) + banner profilo. Stile: Bibbia, sezione 18."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = Path(__file__).parent; S = D.parent/'2027-01_kick_offline/sorgenti'
a = np.array(Image.open(S/'base_glitch.webp').convert('RGB')).astype(float)

def pulisci(x0, y0, x1, y1, soglia=88):
    r = a[y0:y1, x0:x1]
    m = np.array(Image.fromarray(((r.min(2) > soglia)*255).astype('uint8')).filter(ImageFilter.MaxFilter(9))) > 0
    xs = np.arange(x1-x0)
    for y in range(y1-y0):
        if m[y].any():
            for c in range(3): r[y, m[y], c] = np.interp(xs[m[y]], xs[~m[y]], r[y, ~m[y], c])
pulisci(128, 78, 380, 130); pulisci(84, 198, 640, 268); pulisci(660, 962, 1015, 1016)
a[326:450, 110:785] = a[320, 110]

def f(px, w=700):
    t = ImageFont.truetype(str(S/'SpaceGrotesk-VF.ttf'), px); t.set_variation_by_axes([w]); return t
def entra(s, px, largo):
    while f(px).getlength(s) > largo: px -= 1
    return f(px)

def schermata(nome, etichetta, grande, piccola):
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    x, t = 138, f(36)
    for ch in etichetta: d.text((x, 118), ch, font=t, fill='#FFFFFF', anchor='ls'); x += t.getlength(ch)+10
    d.text((94, 248), 'Music, real life & real talk', font=f(46, 500), fill='#DADDE0', anchor='ls')
    d.text((674, 1003), 'kick.com/br0kekiddz', font=f(36, 500), fill='#FFFFFF', anchor='ls')
    g, p = entra(grande, 76, 632), entra(piccola, 36, 632)
    hg, hp = -g.getbbox('H', anchor='ls')[1], -p.getbbox('H', anchor='ls')[1]
    y = 314+(148-hg-hp-26)/2+hg
    d.text((130, y), grande, font=g, fill='#0E0E0E', anchor='ls')
    d.text((131, y+26+hp), piccola, font=p, fill='#0E0E0E', anchor='ls')
    im.save(D/f'{nome}_1920x1080.png', optimize=True)

schermata('kick_inizio', 'UP NEXT', 'STARTING SOON', 'GET IN THE CHAT')
schermata('kick_pausa', 'ON BREAK', 'BE RIGHT BACK', 'DON’T GO ANYWHERE')
schermata('kick_fine', 'THAT’S IT', 'THANKS FOR WATCHING', 'FOLLOW SO YOU DON’T MISS THE NEXT ONE')

# banner: via pallino, testi e riquadro; lo sfondo sotto si ricuce e si rimettono le strisce
b = a.copy()
for (x0, y0, x1, y1, dx) in ((88, 88, 124, 122, 4), (92, 312, 798, 464, 138)):
    k = np.linspace(0, 1, x1-x0)[None, :, None]
    b[y0:y1, x0:x1] = b[y0:y1, x0-4:x0-3]*(1-k)+b[y0:y1, x1+dx:x1+dx+1]*k
scan = b[300:480, 1000:1001].mean(2, keepdims=True)
for x0, y0, w, h, col, o in ((560, 356, 237, 34, '#B629A8', .33), (150, 330, 420, 5, '#53FC18', .6), (94, 396, 320, 30, '#1CACB9', .28),
                             (330, 412, 360, 4, '#1CACB9', .8), (470, 436, 300, 22, '#53FC18', .2)):
    c = np.array([int(col[i:i+2], 16) for i in (1, 3, 5)], float)
    riga = np.where((np.arange(y0, y0+h)//3 % 2) == 0, 1, .78)[:, None, None]
    z = b[y0:y0+h, x0:x0+w]; b[y0:y0+h, x0:x0+w] = z*(1-o)+c*o*riga
im = Image.fromarray(b.clip(0, 255).astype('uint8')).crop((16, 30, 1904, 1062)).resize((1920, 1050), Image.LANCZOS)
im.save(D/'kick_banner_1920x1050.png', optimize=True)
