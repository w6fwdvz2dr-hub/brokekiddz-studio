"""Reel «ce l'hanno bannato finalmente». Tempi in secondi dentro il tratto (0 = 2860 della live).
Uso: python3 reel.py cartella_lavoro uscita.mp4 [--fogli]   (cartella con v.mp4 e a.wav, vedi prepara.sh)"""
import sys, subprocess, numpy as np, cv2, os
import scipy.io.wavfile as wav
from PIL import Image, ImageDraw, ImageFont
Q = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(Q, '../..')
LAV, OUT = sys.argv[1:3]
W, H, FPS, SR = 1080, 1920, 30, 48000
SYNC = -0.50                      # nel file il suono arriva 0,5 s DOPO l'immagine: audio t <-> video t-0,5 (SyncNet + livelli del mixer)
CREMA, ROSSO = (0xF3, 0xEF, 0xE6), (0xD0, 0x2F, 0x36)

# --- inquadrature: (centro x, alto y, altezza) nel 1280x720 originale
#  FASE 1 (fino a 52,3): camera a destra, specchiata -> la raddrizzo. scritta rossa a y<27
#  FASE 2: camera intera. scritta rossa e nomi da y 529 in giu'
def T(v0=None, **k): return dict(v0=v0, **k)
# shot: a = inizio audio; tipo 'F' tutto schermo / 'S' diviso (sopra, sotto); v = tempo video diverso dal sync
D1, D1c = ('d', 640), ('d', 500)      # dearwave medio / stretto (segue la faccia)
H1 = (850, 34, 225)                   # incappucciato fase 1: mento, giacca, mano
D1s = ('d', 300)
HF, HS = ('h', 524), ('h', 430)       # incappucciato fase 2, seguito a mano
D2, D2s = ('d', 520), ('d', 440)

SEG = [  # audio da, a, fermo finale (s)
 (10.36, 12.12, .45), (12.18, 12.76, 0),
 (13.25, 14.80, 0), (18.25, 20.02, 0), (20.78, 23.32, .40),
 (25.42, 27.18, 0), (29.95, 33.76, .50), (35.58, 37.33, 0),
 (52.02, 64.40, 0), (64.90, 66.22, .95)]

SHOT = [ # (inizio audio, tipo, inquadrature, opzioni)
 (10.36, 'F', D1, {}), (11.06, 'F', D1c, dict(vfermo=12.60)),
 (12.18, 'S', (H1, D1s), dict(inn='smear')),
 (13.25, 'F', D1c, dict(inn='smear', pixel=14.28)),
 (18.25, 'F', D1c, dict(inn='smear')), (19.42, 'F', D1, {}),
 (20.78, 'F', D1c, {}), (22.12, 'F', D1, {}),
 (25.42, 'F', D1c, {}), (26.34, 'F', D1, {}),
 (29.95, 'F', D1c, dict(inn='smear')), (31.10, 'F', D1, {}),
 (32.02, 'S', (H1, D1s), {}), (33.04, 'S', (H1, D1s), dict(inn='flash', zoom=1.1)),
 (35.58, 'F', D1, dict(inn='smear')), (36.52, 'F', D1c, {}),
 (52.02, 'F', (1095, 30, 520), dict(v=51.0, inn='flash')),        # finisce prima della dissolvenza della live (52,3)
 (53.30, 'F', HF, dict(inn='smear')), (54.68, 'F', D2, {}),
 (55.70, 'S', (HS, (330, 0, 500)), dict(inn='smear')), (56.75, 'F', D2, {}),
 # da 58,2 a 64,9 il video originale e' congelato: immagini vere della stessa scena, non in sync
 (57.50, 'S', (HS, D2s), dict(v=57.6, fermo=1, inn='colpo')),
 (58.34, 'F', HF, dict(v=66.85)), (59.35, 'F', D2, dict(v=68.2, inn='smear')),
 (60.08, 'S', (HS, D2s), dict(v=68.0, inn='flash')), (61.26, 'F', D2, dict(v=69.25)),
 (62.04, 'F', (576, 0, 520), dict(v=70.95, inn='flash', cy=470)), (63.30, 'F', D2, dict(v=66.85)),
 (64.90, 'F', D2, dict(v=64.42, inn='smear')), (65.60, 'S', (HS, D2s), dict(vfermo=66.70)),
]
# testi: gruppi (fine audio, [righe di (parola, inizio)])
G = [
 (12.12, [[("CE",10.38),("L'HANNO",10.86)],[("BANNATO",11.06)],[("FINALMENTE",11.50)]]),
 (12.76, [[("PERCHÉ?",12.20)]]),
 (14.14, [[("ORA",13.27),("LA",13.50)],[("VIDEOCAMERA",13.64)]]),
 (14.80, [[("È",14.08),("PIÙ",14.14)],[("HIGH",14.28)],[("QUALITY",14.44)]]),
 (19.42, [[("NO,",18.30)],[("CI",18.86),("HANNO",19.04)],[("SOLO",19.18)]]),
 (20.02, [[("SEGNALATO",19.42)]]),
 (22.10, [[("MA",20.80),("TANTO",20.88)],[("STANNO",21.02)],[("ANDANDO",21.32)],[("IN",21.52),("MERDA",21.66)]]),
 (23.32, [[("AL",22.12),("MASSIMO",22.36)],[("VA",22.84),("MEGLIO",22.92)]]),
 (26.34, [[("SONO",25.44),("SOLO",25.60)],[("18",25.82),("O",26.02),("PIÙ",26.12)]]),
 (27.18, [[("MAGARI",26.36)],[("FACCIAMO",26.58)],[("QUALCOSA",26.88)]]),
 (32.00, [[("NON",30.20),("È",30.75),("CHE",31.10)],[("CI",31.34),("HANNO",31.48)],[("BANNATO",31.60)]]),
 (33.03, [[("HANNO",32.02),("MESSO",32.12)],[("IL",32.46),("LIMITE",32.52)]]),
 (33.76, [[("18",33.06),("O",33.32),("PIÙ",33.54)]]),
 (37.33, [[("CE",35.60),("L'HANNO",35.70)],[("MESSO",35.86)],[("IN",36.48),("FACCIA",36.58)]]),
 (54.66, [[("C'È",52.34),("SOLO",52.90),("UN",53.24)],[("CAPITANO",53.60)]]),
 (57.45, [[("C'È",54.70),("SOLO",54.92),("UN",55.40)],[("CAPITANO",55.76)]]),
 (60.06, [[("C'È",57.50),("SOLO",57.70),("UN",57.96)],[("CAPITANO",58.34)]]),
 (64.40, [[("C'È",60.10),("SOLO",61.27),("UN",61.64)],[("CAPITANO",62.06)]]),
 (66.22, [[("UN",64.95)],[("CAPITANO",65.22)]]),
]

# ---------- linea del tempo
segs, t = [], 0.0
for a, b, h in SEG:
    n, nh = round((b-a)*FPS), round(h*FPS); segs.append((round(t*FPS), a, n, nh)); t += (n+nh)/FPS
N = round(t*FPS); print('durata', N/FPS)
def au(f):      # fotogramma -> (tempo audio, fotogrammi dentro il fermo o -1)
    for s, a, n, nh in segs:
        if f < s+n: return a+(f-s)/FPS, -1
        if f < s+n+nh: return a+(n-1)/FPS, f-s-n
def out_t(x):
    for s, a, n, nh in segs:
        if a-1e-6 <= x <= a+n/FPS+1e-6: return s/FPS+x-a
# ---------- video sorgente
RAW = f'{LAV}/v.raw'                # fotogrammi su disco, condivisi tra i processi
if not os.path.exists(RAW):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{LAV}/v.mp4','-f','rawvideo','-pix_fmt','bgr24',RAW], check=True)
SRC = np.memmap(RAW, np.uint8, 'r').reshape(-1, 720, 1280, 3)
facce = np.load(f'{Q}/facce.npy')
def faccia(v0, v1):
    q = facce[int(v0*30):max(int(v1*30), int(v0*30)+3)]; q = q[~np.isnan(q[:,1])]
    if not len(q): q = facce[max(0,int(v0*30)-60):int(v1*30)+60]; q = q[~np.isnan(q[:,1])]
    return (np.median(q[:,1])+np.median(q[:,3]))/2, np.median(q[:,2]), np.median(q[:,4])
def ritaglio(v, c, w, h, z):
    if c[0] == 'h': c = (np.interp(v, _g, _h), 0, c[1])
    i = min(int(round(v*30)), len(SRC)-1); f1 = v < 52.4
    x0, x1, y0, y1 = (742, 1280, 30, 718) if f1 else (0, 1280, 0, 527)
    ch = c[2]/z; cw = ch*w/h
    if cw > x1-x0: cw = x1-x0; ch = cw*h/w
    if ch > y1-y0: ch = y1-y0; cw = ch*w/h
    cx = c[0]; cy = c[1]+c[2]/2
    X = np.clip(cx-cw/2, x0, x1-cw); Y = np.clip(cy-ch/2, y0, y1-ch); s = w/cw
    M = np.float32([[s,0,-X*s],[0,s,-Y*s]])
    # l'inquadratura non esce mai dalla zona pulita
    src = np.array(SRC[i][y0:y1, x0:x1]); M[0,2] += x0*s; M[1,2] += y0*s
    im = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if f1: im = im[:, ::-1]
    b = cv2.GaussianBlur(im, (0,0), 3.2); im = cv2.addWeighted(im, 1.55, b, -.55, 0)
    return im
HT = np.array([(52.8,884),(53.05,930),(53.3,960),(53.8,970),(54.05,914),(54.3,868),(54.8,845),(55.05,884),(55.3,925),(55.8,914),(56.05,884),(57.6,940),(64.4,884),(64.7,900),(64.95,960),(65.2,945),
 (65.45,925),(65.7,868),(66.2,860),(66.45,920),(66.7,930),(66.95,1000),(67.2,990),(67.45,960),(67.7,914),(67.95,860),(68.2,835),(68.45,845),(68.7,930),(68.95,965),(69.2,930)])
_g = np.arange(50, 75, 1/30); _h = cv2.GaussianBlur(np.interp(_g, HT[:,0], HT[:,1])[None], (0,0), 5)[0]
def risolvi(c, v0, v1, pan):
    if c[0] == 'h': return c
    if c[0] != 'd': return c
    cx, fy0, fy1 = faccia(v0, v1); h = c[1]; cx += (12 if v0 < 52.4 else -10)
    y = fy0 - h*(.13 if not pan else .2)
    return (cx, max(y, 0), h)
SH = []
for k, (a, tp, c, o) in enumerate(SHOT):
    b = SHOT[k+1][0] if k+1 < len(SHOT) else 66.22
    seg = [s for s in segs if s[1]-1e-6 <= a < s[1]+s[2]/30][0]; b = min(b, seg[1]+seg[2]/30)
    v0 = o.get('v', a+SYNC); v1 = v0+(b-a)
    cc = [risolvi(q, v0, v1, tp == 'S') for q in (c if tp == 'S' else [c])]
    SH.append((a, b, tp, cc, o, v0))
def shot_at(x):
    for k, s in enumerate(SH):
        if s[0]-1e-6 <= x < s[1]-1e-6: return k
    return len(SH)-1
def pixel(im, n):
    s = cv2.resize(im, (max(1, W//n), max(1, H//n)), interpolation=cv2.INTER_AREA)
    return cv2.resize(s, (W, H), interpolation=cv2.INTER_NEAREST)
yy = np.arange(H, dtype=np.float32)
def velo(c, half, forza):      # scurisce morbido solo dietro al testo, e solo se il fondo e' chiaro
    d = np.abs(yy-c)/half; return 1-forza*np.clip(1.6-d*1.25, 0, 1)
CURVA = np.clip(((np.linspace(0,1,256)**.92-.03)*1.10+.0), 0, 1)*255
CURVA = CURVA.astype(np.uint8)
rng = np.random.default_rng(7); GRANA = [cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)*13 for _ in range(6)]

# ---------- testo: lettere piatte, si muovono nello spazio
F0 = f'{R}/brand/font/Anton-Regular.ttf'
def tex(w, size, col):
    f = ImageFont.truetype(F0, size); l, tt, r, b = f.getbbox(w); asc = f.getmetrics()[0]
    im = Image.new('RGBA', (r-l+8, int(size*1.42)), col+(0,)); ImageDraw.Draw(im).text((4-l, 0), w, font=f, fill=col+(255,))
    A = np.asarray(im).astype(np.float32); A = A[:, :, [2,1,0,3]]; A[:, :, :3] *= A[:, :, 3:]/255; return A
GR = []
for fine, righe in G:
    size = 190 if fine in (54.66,57.45,60.06,64.40) else 235 if len(righe) <= 2 else (205 if len(righe) == 3 else 165)
    while True:
        f = ImageFont.truetype(F0, size); sp = size*.20
        ws = [[f.getbbox(w)[2]-f.getbbox(w)[0] for w, _ in r] for r in righe]
        if max(sum(x)+sp*(len(x)-1) for x in ws) <= 880: break
        size -= 5
    lh = size*1.10; ps = []; nr = len(righe)
    for ri, r in enumerate(righe):
        x = -(sum(ws[ri])+sp*(len(r)-1))/2; y = (ri-(nr-1)/2)*lh
        for wi, (w, a) in enumerate(r):
            ps.append((a, x+ws[ri][wi]/2, y, tex(w, size, CREMA), tex(w, size, ROSSO))); x += ws[ri][wi]+sp
    GR.append((ps[0][0], fine, ps, nr*lh, size))
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def testo(im, x, fr, cy, hold):
    g = [g for g in GR if g[0]-1e-6 <= x < g[1]+1e-6]
    if not g: return im
    g = g[-1]; k = GR.index(g); seg = 1 if k % 2 else -1
    pro = np.clip((x-g[0])/max(g[1]-g[0], .6), 0, 1)
    RG = ry(seg*np.radians(15-22*pro)) @ rx(np.radians(4))
    att = max([i for i, p in enumerate(g[2]) if p[0] <= x+1e-6], default=-1)
    for i, (a, px, py, tc, tr) in enumerate(g[2]):
        if a > x+1e-6: continue
        u = min(1, (x-a)*FPS/6+.18); e = 1+2.2*(u-1)**3+1.2*(u-1)**2   # rimbalzo morbido
        T_ = tr if i == att else tc; h, w = T_.shape[:2]; asse = i % 3
        ang = (1-e)*np.radians(85); Rw = rx(-ang) if asse != 1 else ry(ang*seg)
        q = np.array([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]]) @ Rw.T
        q[:,2] -= (1-e)*420; q += [px, py, 0]; q = q @ RG.T
        z = 1700/(1700+q[:,2]); s = np.float32(np.c_[W/2+q[:,0]*z, cy+q[:,1]*z])
        M = cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]), s)
        L = cv2.warpPerspective(T_, M, (W, H), flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR)
        im = im*(1-L[:,:,3:]/255)+L[:,:,:3]
    return im
# ---------- logo B* crema
lg = Image.open(f'{R}/brand/loghi/BK_B-stella_crema.png').convert('RGBA'); lg = lg.crop(lg.getchannel('A').getbbox())
lg = lg.resize((132, round(132*lg.height/lg.width)), Image.LANCZOS); LG = np.asarray(lg).astype(np.float32)[:, :, [2,1,0,3]]

def base(x, k, hold):
    a, b, tp, cc, o, v0 = SH[k]; v = v0+(x-a) if not o.get('fermo') else v0
    if hold >= 0 and 'vfermo' in o: v = o['vfermo']; cc = [risolvi(q, v, v+.1, tp == 'S') for q in (SHOT[k][2] if tp == 'S' else [SHOT[k][2]])]
    z = o.get('zoom', 1)*(1+.05*(x-a)/max(b-a, .5)) + (.07+.01*hold/3 if hold >= 0 else 0)
    if o.get('fermo'): z += .05
    if tp == 'F': im = ritaglio(v, cc[0], W, H, z)
    else:
        im = np.vstack([ritaglio(v, cc[0], W, H//2, z), ritaglio(v, cc[1], W, H//2, z)]); im[H//2-4:H//2+4] = (14,14,14)
    if 'pixel' in o:
        d = o['pixel']-x
        if d > 0: im = pixel(im, 72 if d > .45 else 54)
        elif d > -.09: im = pixel(im, 20)
    return im
def quadro(f):
    x, hold = au(f); k = shot_at(x); a, b, tp, cc, o, v0 = SH[k]; im = base(x, k, hold); n = round((x-a)*FPS)
    inn = o.get('inn')
    if inn == 'smear' and n < 5 and hold < 0:
        kk = [430, 300, 170, 80, 30][n]
        im = cv2.copyMakeBorder(im, 0, 0, 540, 540, cv2.BORDER_REFLECT); dx = [300, 170, 80, 30, 8][n]
        im = cv2.blur(cv2.blur(im, (kk, 1)), (kk//2+1, 1))[:, 540-dx:540-dx+W]
    # ultima battuta prima della strisciata: parte gia' mossa
    if hold < 0 and k+1 < len(SH) and SH[k+1][4].get('inn') == 'smear' and f+3 < N:
        for d in (1, 2):
            x2, h2 = au(f+d)
            if shot_at(x2) == k+1:
                kk = {1: 260, 2: 90}[d]; im = cv2.copyMakeBorder(im, 0,0,300,300, cv2.BORDER_REFLECT)
                im = cv2.blur(im, (kk, 1))[:, 300+kk//2:300+kk//2+W]; break
    im = cv2.LUT(im, CURVA).astype(np.float32)
    bw = hold >= 0 or o.get('fermo')
    if bw:
        g = im @ np.float32([.114,.587,.299]); g = np.clip((g-118)*1.30+112, 0, 255); im = np.repeat(g[:,:,None], 3, 2)
    else:
        g = im.mean(2, keepdims=True); im = g+(im-g)*1.12
    cy = 1300 if tp == 'F' else 790
    gr = [q for q in GR if q[0]-1e-6 <= x < q[1]+1e-6]
    if gr:
        q = gr[-1]; ht = q[3]
        cy = o.get('cy', 1330) if tp == 'F' else min(790, 925-ht/2)
        lum = im[int(cy-ht/2):int(cy+ht/2):8, 100:980:8].mean(); im *= velo(cy, ht/2+40, float(np.clip((lum-28)/110, .12, .74)))[:, None, None]
    im += GRANA[(f//2) % 6][:, :, None]
    if inn == 'flash' and n < 5 and hold < 0: w = [.95,.7,.42,.2,.08][n]; im = im*(1-w)+255*w
    im = testo(im, x, f, cy, hold)
    if hold >= 0 or inn == 'colpo':
        m = hold if hold >= 0 else n
        if m < 4:                                       # scossa sul colpo
            s = [16,-11,7,-3][m]; im = np.roll(im, s, 0) if False else cv2.warpAffine(im, np.float32([[1.02,0,-10.8],[0,1.02,-19+s]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    al = LG[:, :, 3:]/255; hh, ww = LG.shape[:2]; im[112:112+hh, 48:48+ww] = im[112:112+hh, 48:48+ww]*(1-al)+LG[:,:,:3]*al
    return np.clip(im, 0, 255).astype(np.uint8)

# ---------- audio
def suono():
    _, A = wav.read(f'{LAV}/a.wav'); A = A.astype(np.float64)/32768; tot = int(N/FPS*SR); mix = np.zeros((tot+SR, 2)); sfx = np.zeros((tot+SR, 2))
    stanza = A[int(28.45*SR):int(29.6*SR)]; fd = int(.008*SR)
    for s, a, n, nh in segs:
        p = int(s/FPS*SR); L = int(n/FPS*SR); y = A[int(a*SR):int(a*SR)+L].copy(); r = np.linspace(0,1,fd)[:,None]; y[:fd] *= r; y[-fd:] *= r[::-1]; mix[p:p+L] += y
        if nh: Lh = int(nh/FPS*SR); mix[p+L:p+L+Lh] += stanza[:Lh]
    def colpo(t0):
        tt = np.arange(int(.62*SR))/SR; ph = 2*np.pi*np.cumsum(38+95*np.exp(-tt*22))/SR
        y = np.tanh(2.2*np.sin(ph))*np.exp(-tt*6.5)*.62; y += np.random.default_rng(1).normal(0,.22,len(tt))*np.exp(-tt*70); y[-900:] *= np.linspace(1,0,900)
        p = int(t0*SR); m = min(len(y), len(sfx)-p); sfx[p:p+m] += y[:m, None]
    for s, a, n, nh in segs:
        if nh: colpo((s+n)/FPS)
    _, w = wav.read(f'{Q}/sfx/whoosh-short.wav'); w = w.astype(np.float64)/(2147483648 if w.dtype == np.int32 else 32768); w = w if w.ndim == 1 else w.mean(1); w = w/np.abs(w).max()*.20
    for s in SH:
        t0 = out_t(s[0])
        if s[4].get('inn') == 'colpo': colpo(t0)
        if s[4].get('inn') == 'smear': p = max(0, int((t0-.12)*SR)); sfx[p:p+len(w)] += w[:, None]
    mix = mix[:tot]*.62 + sfx[:tot]*.62
    e = int(.12*SR); mix[-e:] *= np.linspace(1,0,e)[:,None]
    wav.write(f'{LAV}/mix.wav', SR, (np.clip(mix, -1, 1)*32767).astype(np.int16))

if '--cover' in sys.argv:
    cv2.imwrite(OUT, quadro(round(1.93*FPS)), [cv2.IMWRITE_JPEG_QUALITY, 95]); sys.exit()
if '--prova' in sys.argv:
    fs = [min(N-1, round((out_t(max(s[0], segs[0][1]))+min((s[1]-s[0])*.75, 2))*30)) for s in SH] + [s+n+4 for s,a,n,nh in segs if nh]
    ims = [cv2.resize(quadro(f), (270, 480), interpolation=cv2.INTER_AREA) for f in sorted(fs)]
    while len(ims) % 9: ims.append(np.zeros((480,270,3), np.uint8))
    cv2.imwrite(OUT, np.vstack([np.hstack(ims[i:i+9]) for i in range(0, len(ims), 9)])); sys.exit()
if '--pezzo' in sys.argv:
    i = int(sys.argv[-1]); K = 4; r = range(N*i//K, N*(i+1)//K)
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','8','-preset','ultrafast',f'{LAV}/p{i}.mp4'], stdin=subprocess.PIPE)
    cv2.setNumThreads(1)
    for f in r: p.stdin.write(quadro(f).tobytes())
    p.stdin.close(); p.wait(); sys.exit()
suono()
ps = [subprocess.Popen([sys.executable, __file__, LAV, OUT, '--pezzo', str(i)], stdout=subprocess.DEVNULL) for i in range(4)]
assert not any([p.wait() for p in ps])
open(f'{LAV}/l.txt','w').write(''.join(f"file 'p{i}.mp4'\n" for i in range(4)))
import json, re
af = 'highpass=f=30,alimiter=limit=0.7:level=0,loudnorm=I=-14:TP=-1.5:LRA=9'
r = subprocess.run(['ffmpeg','-hide_banner','-i',f'{LAV}/mix.wav','-af',af+':print_format=json','-f','null','-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):]); af += f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}"
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',f'{LAV}/l.txt','-i',f'{LAV}/mix.wav','-af',af,'-ar','48000','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','19','-maxrate','10M','-bufsize','16M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',OUT], check=True)
