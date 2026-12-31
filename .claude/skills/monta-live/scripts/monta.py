"""Monta un video da una live lunga partendo da una scaletta. Uso: python3 monta.py scaletta.py [--solo-audio]
La scaletta (Python) definisce: SRC, OUT, LAV, FONT, LOGO, VOCI, RIT, SCHERMO, PEZZI. Vedi SKILL.md."""
import sys, os, re, json, subprocess, runpy, functools
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voce
SR, FPS = 48000, 30
C = runpy.run_path(sys.argv[1]); SRC, OUT, LAV = C['SRC'], C['OUT'], C['LAV']
os.makedirs(LAV + '/s', exist_ok=True)
RX, RY = zip(*C['RIT'])
rit = lambda t: float(np.interp(t, RX, RY)) / 1000          # di quanto il suono arriva dopo l'immagine

def ff(a, **k):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + a, capture_output=True, **k)
    if r.returncode: raise RuntimeError(r.stderr.decode()[-900:])
    return r.stdout
def suono(f, a, d, live=False):
    n = round(d * SR)
    x = np.frombuffer(ff((['-ss', f'{a:.4f}', '-t', f'{d+.3:.4f}', '-i', f] if live else ['-i', f, '-ss', f'{max(0,a):.4f}', '-t', f'{d+.3:.4f}'])
        + ['-vn', '-af', 'aresample=48000:async=1:first_pts=0' if live else 'aresample=48000', '-ac', '2', '-f', 'f32le', '-']), np.float32).reshape(-1, 2).astype(float)[:n]
    return np.pad(x, ((0, n - len(x)), (0, 0)))
def lufs(y):
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
        input=y.astype(np.float32).tobytes(), capture_output=True).stderr.decode())[-1])
def file_voce(a, b):
    c = [(f, f0) for f, f0, d in C['VOCI'] if f0 <= a + .01 and b - .01 <= f0 + d]
    return c[0] if c else None
def dividi(a, d, v):
    "mix della live -> (voce, resto), allineati al campione"
    x = suono(SRC, a, d, True); y = suono(v[0], a - v[1] - .05, d + .1); n = 2 ** int(np.ceil(np.log2(len(y) + len(x)))); w = min(len(x), 4 * SR)
    c = np.fft.irfft(np.fft.rfft(y.mean(1), n) * np.conj(np.fft.rfft(x[:w].mean(1), n)), n)[:4800]; l = int(np.argmax(c)); y = y[l:l + len(x)]
    y = np.pad(y, ((0, len(x) - len(y)), (0, 0))); g = (x * y).sum() / ((y * y).sum() + 1e-9); return g * y, x - g * y

# ---------- 1. tempi: parole vere, tagli dopo che la voce si e' spenta
def tempi(p):
    v = file_voce(p['a'], p['b']); p['v_'] = v; p['cap'] = []
    if p.get('testo') and v:
        f, f0 = v; blocchi = [b.strip() for b in p['testo'].split('|')]; k0 = max(0, p['a'] - f0 - .15)
        W = voce.allinea(f, k0, p['b'] + .35 - f0 - k0, ' '.join(blocchi)); i = 0
        for b in blocchi:
            n = len([w for w in b.split() if re.search(r"[a-zàèéìòùA-ZÀÈÉÌÒÙ0-9]", w)]); q = W[i:i+n]; i += n
            p['cap'].append([f0 + q[0][1], f0 + q[-1][2], b.upper()])
        if not p.get('fermo'):
            p['a'] = p['cap'][0][0] - .14; p['b'] = f0 + voce.fine_parola(f, W[-1][2]) + .02 + p.get('dopo', 0)   # entra ed esce sulla voce
    p['b'] = p['a'] + round((p['b'] - p['a']) * FPS) / FPS

# ---------- 2. inquadrature
@functools.lru_cache(1)
def _volti():
    from mediapipe.tasks.python import vision, BaseOptions
    return vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=C['VOLTI']), num_faces=5, min_face_detection_confidence=.35))
def guarda(t0, d, n=7):
    "volti visti nell'immagine: [(cx, cy, altezza, quanto muove la bocca)] e se c'e' lo schermo del programma"
    import mediapipe as mp
    v = np.frombuffer(ff(['-ss', f'{t0:.3f}', '-i', SRC, '-vf', f'fps={n/d:.3f}', '-frames:v', str(n), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']), np.uint8).reshape(-1, 720, 1280, 3)
    T = []
    for fr in v:
        for L in _volti().detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr))).face_landmarks:
            P = np.array([(q.x * 1280, q.y * 720) for q in L]); h = np.ptp(P[:, 1]); c = P.mean(0); m = abs(P[13, 1] - P[14, 1]) / h
            for z in T:
                if np.hypot(*(z['c'] - c)) < z['h'] * .9: z['c'] = z['c'] * .5 + c * .5; z['h'] = z['h'] * .5 + h * .5; z['m'].append(m); break
            else: T.append(dict(c=c, h=h, m=[m]))
    S = v[:, 200:600, 100:600].mean((0, 1, 2)); schermo = S[0] > S[1] * 2 and S[0] > 45
    return [(float(z['c'][0]), float(z['c'][1]), float(z['h']), float(np.std(z['m']))) for z in T if len(z['m']) >= 2], schermo
def inquadra(s, k):
    "stretto e largo alternati, sempre dentro l'area senza nomi e mail"
    c = f"{LAV}/s/{s['img']:.3f}_{s['n']}.json"          # volti gia' cercati: non si rifanno
    if os.path.exists(c): vol, sch = json.load(open(c))
    else: vol, sch = guarda(s['img'], s['n'] / FPS); json.dump([vol, bool(sch)], open(c, 'w'))
    x0, y0, x1, y1 = C['SCHERMO'] if sch else s.get('area', C['LIBERA']); W, H = x1 - x0, y1 - y0
    vol = [z for z in vol if x0 < z[0] < x1 and y0 < z[1] < y1]
    larga = min(W, H * 16 / 9)
    if not vol: w = larga * (1 if k % 2 == 0 else .72); cx, cy = s.get('cx', (x0 + x1) / 2), y0 + H * .45
    else:
        z = max(vol, key=lambda z: z[2] * (.4 + 12 * z[3])); s['volto'] = z
        if k % 2 == 0 and not s.get('stretto'): w = larga; cx = np.mean([q[0] for q in vol] + [z[0]]); cy = y0 + H / 2
        else: w = max(C.get('MINIMO', 430), min(larga * .8, z[2] * 3.6)); cx, cy = z[0], z[1] + z[2] * .12
    h = w * 9 / 16; return round(float(np.clip(cx - w / 2, x0, x1 - w))), round(float(np.clip(cy - h * .5, y0, y1 - h))), round(w / 2) * 2, round(h / 2) * 2
def tagli(p):
    "taglia dove inizia una frase; canto: sulle battute scelte in p['bat']"
    if p.get('riprese'): return p['riprese']
    a, b = p['a'], p['b']; T = [a]; mi, ma = p.get('passo', (1.9, 4.2)); cand = p.get('bat') or [c[0] - .06 for c in p['cap'][1:]]
    for c in cand:
        while c - T[-1] > ma: T.append(T[-1] + (c - T[-1]) / max(2, np.ceil((c - T[-1]) / ma)))
        if c - T[-1] >= mi and b - c > .9: T.append(c)
    while b - T[-1] > ma: T.append(T[-1] + (b - T[-1]) / max(2, np.ceil((b - T[-1]) / ma)))
    return [(t, 0) for t in T]
def rendi(i, s):
    x, y, w, h = s['r']; f = f"{LAV}/s/{i:03d}.mp4"
    k = json.dumps([s['img'], s['n'], s['r']]); 
    if os.path.exists(f + '.k') and open(f + '.k').read() == k: return
    ff(['-ss', f"{s['img']:.3f}", '-i', SRC, '-an', '-vf', f'fps=30,crop={w}:{h}:{x}:{y},hqdn3d=2:1.5:3:3,scale=1920:1080:flags=lanczos,setsar=1,unsharp=5:5:0.7,eq=contrast=1.12:saturation=1.1:gamma=1.05,noise=alls=7:allf=t,format=yuv420p',
        '-frames:v', str(s['n']), '-c:v', 'libx264', '-crf', '18', '-preset', 'ultrafast', '-threads', '1', f])
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip(', \n'))
    assert n == s['n'], (i, n, s['n']); open(f + '.k', 'w').write(k)

# ---------- 3. audio
def audio(P):
    tot = sum(p['n'] for p in P) * SR // FPS; out = np.zeros((tot + SR, 2))
    def uno(p):
        d = p['n'] / FPS; v = p['v_']
        if p.get('canto') or not v: x = suono(SRC, p['a'], d, True)
        else: y, r = dividi(p['a'], d, v); x = y + r * p.get('base', .35)
        g = 10 ** ((p.get('lufs', -14.3) - lufs(x)) / 20); x = x * g; c = None
        if p.get('coda'):                                    # la parola finisce sopra il pezzo dopo, niente taglio a meta'
            e = p['a'] + d; vv = file_voce(e - 2, p['coda']); y, _ = dividi(e - 2, p['coda'] - e + 2, vv); c = y[2 * SR:] * g; m = min(len(c), int(.06 * SR)); c[-m:] *= np.linspace(1, 0, m)[:, None]
        if p.get('pulisci'):                                 # toglie l'avanzo della parola prima
            m = round((p['pulisci'] - p['a']) * SR); _, r = dividi(p['a'], 2, file_voce(p['a'], p['a'] + 2)); w = np.zeros(2 * SR); w[:m] = 1; w[m:m+720] = np.linspace(1, 0, 720); x[:2*SR] = x[:2*SR] * (1 - w[:, None]) + r * g * w[:, None]
        q = int(.012 * SR); r = np.linspace(0, 1, q)[:, None]; x[:q] *= r; x[-q:] *= r[::-1]; return x, c
    with ThreadPoolExecutor(3) as e: R = list(e.map(uno, P))
    for p, (x, c) in zip(P, R):
        i = round(p['t'] * SR); out[i:i+len(x)] += x
        if c is not None: out[i+len(x)-240:i+len(x)-240+len(c)] += c * np.minimum(np.arange(len(c)) / 240, 1)[:, None]
    out[:tot].astype(np.float32).tofile(LAV + '/a.f32')

# ---------- 4. scritte
def card(t, f, z, x=None):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', (1920, 1080), (14, 14, 14, 0)); d = ImageDraw.Draw(im); F = ImageFont.truetype(C['FONT'], z); a, b = t.split('|')
    x = x or (1920 - d.textlength(a + ' ' + b, font=F)) / 2; y = 1040 - d.textbbox((0, 0), a, font=F)[3]; w = d.textlength(a + ' ', font=F)
    for o, c in ((8, '#0E0E0E'), (0, None)): d.text((x + o, y + o), a, font=F, fill=c or '#F3EFE6'); d.text((x + o + w, y + o), b, font=F, fill=c or '#D02F36')
    im.save(f)
fm = lambda s: f'{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}'
def scritte(P):
    E = []
    for p in P:
        o = p['t'] - p['a']; fine = p['a'] + p['n'] / FPS
        for i, (s, e, x) in enumerate(p['cap']):
            e = p['cap'][i+1][0] - .06 if i + 1 < len(p['cap']) and p['cap'][i+1][0] - e < .7 else e + .3; s = max(s - .04, p['a']); e = min(e, fine)
            if e - s > .12: E.append((s + o, e + o, x))
    r = '\n'.join(f'Dialogue: 0,{fm(a)},{fm(b)},S,,0,0,0,,{{\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}{x}' for a, b, x in E)
    open(LAV + '/s.ass', 'w').write('[Script Info]\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Italic,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: S,Anton,112,&H00E6EFF3,&H000E0E0E,&H000E0E0E,0,0,1,6,2,2,80,80,60\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n' + r)
    json.dump([(round(a, 2), round(b, 2), x) for a, b, x in E], open(LAV + '/scritte.json', 'w'), ensure_ascii=False)

if __name__ == '__main__':
    P = [dict(p) for p in C['PEZZI']]; t = 0
    for p in P: tempi(p); p['n'] = round((p['b'] - p['a']) * FPS); p['t'] = t; t += p['n'] / FPS
    S = []
    for p in P:
        T = tagli(p); k = [round((z[0] - p['a']) * FPS) for z in T] + [p['n']]; k[0] = 0        # la prima inquadratura parte sempre col pezzo
        for i, z in enumerate(T):
            q = z[0] + z[1]; S.append(dict(t=p['t'] + k[i] / FPS, n=k[i+1] - k[i], img=round(q - rit(q), 3), **{x: p[x] for x in ('area', 'cx', 'stretto') if x in p}, **(z[2] if len(z) > 2 else {})))
    print('durata', fm(t), 'pezzi', len(P), 'inquadrature', len(S), flush=True)
    assert sum(s['n'] for s in S) == sum(p['n'] for p in P) and min(s['n'] for s in S) > 0, 'immagini e suono hanno lunghezze diverse'
    audio(P); scritte(P)
    json.dump([dict(t=round(p['t'], 2), a=round(p['a'], 3), n=p['n'], titolo=p.get('titolo')) for p in P], open(LAV + '/pezzi.json', 'w'))
    if '--solo-audio' in sys.argv: sys.exit()
    fuori = [i for i, s in enumerate(S) if not s.get('r')]
    with ProcessPoolExecutor(4) as e:
        for i, r in zip(fuori, e.map(inquadra, [S[i] for i in fuori], fuori)): S[i]['r'] = r
    with ThreadPoolExecutor(4) as e: list(e.map(lambda z: rendi(*z), enumerate(S)))
    json.dump(S, open(LAV + '/inquadrature.json', 'w'))
    open(LAV + '/s/l.txt', 'w').write(''.join(f"file '{i:03d}.mp4'\n" for i in range(len(S))))
    A = ['-f', 'concat', '-i', LAV + '/s/l.txt', '-i', C['LOGO'], '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', LAV + '/a.f32']; g = "[1:v]scale=110:-1[lg];[0:v][lg]overlay=60:50[z0]"; n = 0
    for p in P:
        if p.get('titolo'):
            tx, z, x, y, d = p['titolo']; f = f'{LAV}/card{n}.png'; card(tx, f, z, x); A += ['-loop', '1', '-framerate', '30', '-t', f'{d:.3f}', '-itsoffset', f"{p['t']:.3f}", '-i', f]
            g += f";[z{n}][{n+3}:v]overlay=0:{y}:eof_action=pass[z{n+1}]"; n += 1
    ff(A + ['-filter_complex', g + f";[z{n}]subtitles={LAV}/s.ass:fontsdir={os.path.dirname(C['FONT'])}[v]", '-map', '[v]', '-map', '2:a', '-af', 'aresample=192000,alimiter=limit=0.7:level=false,aresample=48000',
        '-t', f'{t:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-maxrate', '12M', '-bufsize', '24M', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT]); print('FATTO', OUT)
