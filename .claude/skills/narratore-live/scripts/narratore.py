"""Monta la voce fuori campo su un video finito: fermi con zoom, botta e risposta, clip extra, musica, effetti.
python narratore.py scaletta.py [--prova | --solo-audio]      Serve: numpy, opencv-python-headless, ffmpeg"""
import sys, os, glob, json, wave, hashlib, runpy, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
C = runpy.run_path(sys.argv[1]); R, F = 48000, 60; V, LAV = C['VIDEO'], C['LAV']; LW, LH = C['AREA']
PRE, POST, CODA = C.get('PRE', .35), C.get('POST', .9), C.get('CODA', 0); os.makedirs(LAV, exist_ok=True); rng = np.random.default_rng(3)
ff = lambda *a: subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *map(str, a)], check=True)
def suono(f, af=None, ch=2):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn'] + (['-af', af] if af else []) + ['-ac', str(ch), '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(o, 'float32').astype(float).reshape(-1, ch)

# ---------- suoni ----------
T = lambda d: np.arange(int(d * R)) / R
def env(x, a=.006, b=.02):
    x = x.copy(); i, j = min(int(a * R), len(x) // 2), min(int(b * R), len(x) // 2); s = (slice(None),) + (None,) * (x.ndim - 1)
    if i: x[:i] *= np.linspace(0, 1, i)[s]
    if j: x[-j:] *= np.linspace(1, 0, j)[s]
    return x
def boom(): t = T(2); return .55 * np.sin(2 * np.pi * (41 * t + 9 * (1 - np.exp(-t * 10)))) * np.exp(-t * 2.7) + .1 * rng.standard_normal(len(t)) * np.exp(-t * 30)
def ding(f=1318, g=.16): t = T(1.3); return g * sum(k * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, k, d in ((1, 1, 4), (2.01, .5, 6), (3.9, .25, 9)))
def cassa():
    x = np.zeros(int(1.8 * R)); n = int(.05 * R)
    for s in (0, .07): i = int(s * R); x[i:i + n] += .25 * rng.standard_normal(n) * np.exp(-np.arange(n) / R * 70)
    for f in (1760, 2217): d = ding(f, .13); i = int(.14 * R); x[i:i + len(d)] += d[:len(x) - i]
    return x
def soffio(): t = T(.4); return .3 * np.convolve(rng.standard_normal(len(t)), np.ones(14) / 14, 'same') * (t / .4) ** 2
SUONI = dict(boom=lambda: .7 * boom(), ding=lambda: .8 * ding(), cassa=lambda: .85 * cassa())
ir = rng.standard_normal((int(2.2 * R), 2)) * np.exp(-T(2.2) * 3.1)[:, None]; ir = np.stack([np.convolve(ir[:, c], np.ones(6) / 6, 'same') for c in (0, 1)], 1); ir[:int(.025 * R)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
def banda(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / R); H = 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4); return np.fft.irfft(np.fft.rfft(x, axis=0) * H[:, None], len(x), axis=0)
ir = banda(ir, 260, 4800); ir /= np.sqrt((ir ** 2).sum(0))
def riv(x, g=.46, coda=1.5):                               # parte 35 ms dopo, senza bassi ne' acuti, e si spegne prima che riparlino
    n = 2 ** int(np.ceil(np.log2(len(x) + len(ir)))); X = np.fft.rfft(x, n); y = g * np.stack([np.fft.irfft(X * np.fft.rfft(ir[:, c], n), n)[:len(x) + len(ir)] for c in (0, 1)], 1)
    y = np.concatenate([np.zeros((int(.035 * R), 2)), y]); i = len(x); y = y[:i + int(coda * R)]; y[i:] *= (np.linspace(1, 0, len(y) - i) ** 1.3)[:, None]; return y
def eco(x):
    o = np.zeros((len(x) + int(1.2 * R), 2)); o[:len(x)] += x[:, None]
    for j, (d, g) in enumerate(((.13, .26), (.27, .15), (.42, .08))): i = int(d * R); o[i:i + len(x), j % 2] += g * x; o[i:i + len(x), 1 - j % 2] += g * .5 * x
    q = riv(x, .22); m = min(len(q), len(o)); o[:m] += q[:m]; return o
# volumi: il narratore sta 1-2 dB sopra di loro, non di piu'
LIV = dict(n=-13, s=-14, d=-12.5); LIVE_DB = -13; SU, GIU = C.get('MUSICA_DB', (-23, -33))
def pari(x, db):
    e = np.array([np.sqrt((x[k:k + 2400] ** 2).mean()) for k in range(0, max(1, len(x) - 2400), 2400)]); return x * 10 ** (db / 20) / np.sqrt((e[e > e.max() * .12] ** 2).mean())
def parla(X, a, b):                                        # dove la voce suona davvero: nelle pause la musica risale
    k = 480; x = X[int(a * R):int(b * R)]; o = []
    for i in np.flatnonzero(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) > .012):
        if o and i * .01 - o[-1][1] < .4: o[-1][1] = i * .01 + .01
        else: o.append([i * .01, i * .01 + .01])
    return o
def sotto(m, dur, voci, fi=.03, fo=.3):                    # musica sotto il narratore
    m = np.tile(m, (int(dur * R) // len(m) + 1, 1))[:int(dur * R)]; t = np.arange(len(m)) / R; k = np.zeros(len(m))
    for a, b in voci: k = np.maximum(k, np.clip((t - a + .1) / .1, 0, 1) * np.clip((b + .15 - t) / .15, 0, 1))
    return env(m * (10 ** ((SU + (GIU - SU) * k) / 20))[:, None], fi, fo)
# pulizia della voce della live: la camera mobile e' ovattata, il microfono fisso va solo livellato
PULITO = dict(mobile='highpass=f=95,afftdn=nr=8:nf=-48,equalizer=f=600:t=o:w=1.2:g=-3,equalizer=f=3200:t=o:w=1.4:g=5,highshelf=f=6000:g=4,dynaudnorm=f=300:g=9:m=4:p=0.8:r=0.15:t=0.006,acompressor=threshold=0.14:ratio=2.5:attack=8:release=160,deesser=i=0.25',
              fissa='highpass=f=80,dynaudnorm=f=300:g=9:m=4:p=0.8:r=0.18:t=0.006,acompressor=threshold=0.15:ratio=2.5:attack=8:release=160')
def pulisci(A, a, b, come):
    i, j = int(a * R), min(len(A), int(b * R)); z = A[i:j]
    o = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-af', PULITO[come], '-ar', str(R), '-f', 'f32le', '-'], input=z.astype('float32').tobytes(), capture_output=True, check=True).stdout, 'float32').astype(float).reshape(-1, 2)
    o = np.pad(o, ((0, max(0, len(z) - len(o))), (0, 0)))[:len(z)]; o = o * 10 ** (LIVE_DB / 20) / max(1e-4, np.percentile(np.sqrt((o[:len(o) // 2400 * 2400].mean(1).reshape(-1, 2400) ** 2).mean(1)), 85))
    w = env(np.ones(len(z)), .04, .04)[:, None]; return i, j, o * w + z * (1 - w)
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../editing-videos/library/music/music-')
def giro(f, a, dur, k, x=2400):
    if k == 1:                                             # brano intero o libreria CC0 ('cc0:tension-22s')
        y = suono(LIB + f[4:] + '.mp3' if f.startswith('cc0:') else f)[int(a * R):int((a + dur) * R)]; return y / np.sqrt((y ** 2).mean())
    Y = suono(f); m = round(dur * R); g = np.median(np.stack([Y[round((a + i * dur) * R):round((a + i * dur) * R) + m + x] for i in range(k)]), 0)
    r = np.linspace(0, 1, x)[:, None]; g[:x] = g[:x] * r + g[m:m + x] * (1 - r); g = g[:m]; return g / np.sqrt((g ** 2).mean())

# ---------- eventi: a parita' di secondo restano nell'ordine scritto, un fotogramma uno dall'altro ----------
EV = sorted(enumerate(C['EVENTI']), key=lambda q: q[1]['t']); ult = -1
def durata(e):
    if e.get('rip'): return round((e['rip'][1] - e['rip'][0]) * F)
    if e.get('clip'): return round(sum(c[1] for c in e['clip']) * F)
    return round((PRE + e['p'][-1][1] - e['p'][0][0] + POST) * F)
P = []
for n, e in EV: f = max(round(e['t'] * F), ult + 1); ult = f; P.append(dict(n=n, e=e, f=f, d=durata(e)))
nuovo = lambda f: f + sum(p['d'] for p in P if p['f'] < f)
for p in P: p['s'] = nuovo(p['f']) / F

def audio():
    A = suono(V); MU = {k: giro(*v) for k, v in C['MUSICHE'].items()}; primo = next(iter(MU), None)
    with ThreadPoolExecutor(4) as ex:
        for i, j, o in list(ex.map(lambda q: pulisci(A, *q), C.get('PULISCI', []))): A[i:j] = o
    VO = {k: suono(f, 'highpass=f=55,rubberband=pitch=0.965,bass=g=3:f=130,equalizer=f=3500:t=q:w=1:g=2.5,acompressor=threshold=0.1:ratio=3:attack=8:release=140:makeup=2,loudnorm=I=-13.5:TP=-1.5:LRA=7', 1)[:, 0] for k, f in C['VOCI'].items()}
    tratti = C.get('TRASCRIZIONE') and os.path.exists(C['TRASCRIZIONE']) and json.load(open(C['TRASCRIZIONE']))
    if tratti and primo:                                   # musica solo nei vuoti: muta quando parlano
        q = 0
        for s in tratti + [dict(a=len(A) / R, b=0)]:
            a, b = q, s['a']; q = max(q, s['b'])
            if b - a > 1.3 and not any(x < b and a < y for x, y in C['MUTO']) and not any(a - .6 < p['e']['t'] < b + .6 for p in P):
                x = np.tile(MU[primo], (int((b - a) * R) // len(MU[primo]) + 1, 1))[:int((b - a) * R)] * 10 ** (-19 / 20); i = int(a * R); x = env(x, .12, .12)[:len(A) - i]; A[i:i + len(x)] += x
    for o in C.get('SOPRA', []):                           # abbassa loro mentre il narratore parla sopra le scene
        a, b = o['t'] - .1, o['t'] + o['p'][-1][1] - o['p'][0][0] + .1; t = np.arange(len(A)) / R; A *= (1 - .82 * np.clip((t - a + .25) / .25, 0, 1) * np.clip((b + .35 - t) / .35, 0, 1))[:, None]
    pz, q = [], 0
    for p in P: pz += [env(A[round(q / F * R):round(p['f'] / F * R)], .008, .02), np.zeros((round(p['d'] / F * R), 2))]; q = p['f']
    pz += [A[round(q / F * R):], np.zeros((round(CODA * R), 2))]; L = np.concatenate(pz); M = np.zeros((len(L) + 5 * R, 2))
    def add(x, t): i = max(0, round(t * R)); x = x if x.ndim == 2 else np.repeat(x[:, None], 2, 1); M[i:i + len(x)] += x[:len(M) - i]
    for p in P:
        e, s, d = p['e'], p['s'], p['d'] / F; add(soffio(), s - .36)
        if e.get('rip'):
            x = A[int(e['rip'][0] * R):][:round(d * R)]; add(env(x, .015, .015) * min(2.2, .16 / max(.02, np.sqrt((x ** 2).mean()))), s); continue
        X, o = VO[e['v']], e['p'][0][0]; T0 = s + PRE
        if primo: add(sotto(MU[e.get('m', primo)], d + .25, [(PRE + a - o + u, PRE + a - o + v) for a, b, _ in e['p'] for u, v in parla(X, a, b)]), s)
        for a, b, modo in e['p']: x = pari(env(X[int(a * R):int(b * R)]), LIV[modo]); add(eco(x) if modo == 'd' else x, T0 + a - o)
        for a, b in e.get('r', []): add(riv(env(X[int(a * R):int(b * R)], .02, .05)), T0 + a - o)
        for a, k in e.get('e', []): add(SUONI[k](), T0 + a - o - (.03 if k == 'boom' else 0))
    for e in C.get('SOPRA', []):
        X, o = VO[e['v']], e['p'][0][0]; T0 = nuovo(round(e['t'] * F)) / F + (e['t'] - round(e['t'] * F) / F)
        for a, b, modo in e['p']: add(pari(env(X[int(a * R):int(b * R)]), LIV[modo]), T0 + a - o)
        for a, b in e.get('r', []): add(riv(env(X[int(a * R):int(b * R)], .02, .05)), T0 + a - o)
        for a, k in e.get('e', []): add(SUONI[k](), T0 + a - o)
        if primo and e.get('musica'):                      # (da, a) secondi del montaggio
            u, v = e['musica']; u1 = nuovo(round(u * F)) / F; add(sotto(MU[e.get('m', primo)], v - u, [(T0 - u1 + a - o + p, T0 - u1 + a - o + q) for a, b, _ in e['p'] for p, q in parla(X, a, b)], .05, .8), u1)
    X = L + M[:len(L)]; h = 240; q = np.maximum.reduceat(np.abs(X).max(1), np.arange(0, len(X), h)); q = np.array([q[max(0, i - 3):i + 4].max() for i in range(len(q))])
    k = np.convolve(np.pad(np.minimum(1, .8 / np.maximum(q, 1e-6)), 3, 'edge'), np.ones(7) / 7, 'valid'); X = (X * np.interp(np.arange(len(X)), np.arange(len(k)) * h + h / 2, k)[:, None]).clip(-.85, .85)
    def scrivi(X): w = wave.open(LAV + '/mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((X * 32767).astype('<i2').tobytes()); w.close()
    scrivi(X); m = subprocess.run(['ffmpeg', '-hide_banner', '-i', LAV + '/mix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    l = float(m.rsplit('I:', 1)[1].split()[0])              # volume totale: mai sopra -13.5 LUFS
    if l > -13.5: scrivi(X * 10 ** ((-13.5 - l) / 20))
    print('volume', min(l, -13.5), 'LUFS'); return len(A) / R

# ---------- video ----------
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-threads', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '15360']
ss = lambda t: f'{max(0, t - .004):.4f}'
def quadro(f):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', ss(f / F), '-i', V, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout, 'uint8').reshape(1080, 1920, 3)
def rendi(z):
    import cv2
    tipo, a, x = z; o = f'{LAV}/{tipo}_' + hashlib.md5(json.dumps([V, a, x if tipo in 'vc' else [x['e'], x['d']]], default=str).encode()).hexdigest()[:12] + '.mp4'
    if os.path.exists(o + '.ok'): return o
    if tipo == 'v': n = x - a; ff('-threads', 1, '-ss', ss(a / F), '-i', V, '-an', '-vf', 'fps=60:start_time=0,setsar=1', '-frames:v', n, *ENC, o)
    elif tipo == 'r':
        p, q, c, s = x['e']['rip']; n = x['d']; w, h = int(LW / s) // 2 * 2, int(LH / s) // 2 * 2; x0 = int(min(max(c[0] - w / 2, 0), LW - w)); y0 = int(min(max(c[1] - h / 2, 0), LH - h))
        ff('-ss', ss(p), '-i', V, '-an', '-filter_complex', f'[0:v]fps=60:start_time=0,split[a][b];[b]crop={w}:{h}:{x0}:{y0},scale={LW}:{LH}:flags=lanczos[z];[a][z]overlay=0:0,setsar=1,format=yuv420p[o]', '-map', '[o]', '-frames:v', n, *ENC, o)
    elif tipo == 'k':
        K = x['e']['clip']; n = x['d']; i, g, tot = [], [], 0
        for q, (t, l, c) in enumerate(K):
            m = n - tot if q == len(K) - 1 else round(l * F); tot += m; i += ['-ss', t, '-i', C['LIVE']]
            g.append(f'[{q}:v]fps=60:start_time=0,crop={c[0]}:{c[1]}:{c[2]}:{c[3]},scale={LW}:{LH}:flags=lanczos,pad=1920:1080:0:0,setsar=1,trim=end_frame={m},setpts=PTS-STARTPTS[v{q}]')
        g.append(''.join(f'[v{q}]' for q in range(len(K))) + f'concat=n={len(K)}:v=1[a]')
        if C.get('CORNICE'): i += ['-loop', 1, '-framerate', 60, '-i', C['CORNICE']]; g.append(f'[a][{len(K)}]overlay=shortest=1,format=yuv420p[o]')
        else: g.append('[a]format=yuv420p[o]')
        ff(*i, '-filter_complex', ';'.join(g), '-map', '[o]', '-frames:v', n, *ENC, o)
    else:
        im = quadro(a - 1); n = x['d'] if tipo == 'f' else x; Z = []
        if tipo == 'f': e = x['e']; Z = [(round((PRE + t - e['p'][0][0]) * F), c, s) for t, c, s in e.get('z', [])]
        q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '60', '-i', '-', '-vf', 'scale=out_color_matrix=bt709,setsar=1', *ENC, o], stdin=subprocess.PIPE)
        for k in range(n):
            b = im
            if tipo == 'f' and not e.get('cartello'):      # il cartello resta intero e immobile
                u = [z for z in Z if z[0] <= k]; k0, c, s = u[-1] if u else (0, Z[0][1] if Z else (LW / 2, LH / 2), 1); s *= 1 + .05 * (k - k0) / n; w, h = LW / s, LH / s; x0 = min(max(c[0] - w / 2, 0), LW - w); y0 = min(max(c[1] - h / 2, 0), LH - h)
                l = cv2.warpAffine(im[:LH, :LW], np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (LW, LH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                if k < 5: l = cv2.addWeighted(l, 1, np.full_like(l, 255), .5 * (1 - k / 5), 0)
                b = im.copy(); b[:LH, :LW] = l
            q.stdin.write(b.tobytes())
        q.stdin.close(); assert q.wait() == 0
    c = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', o], capture_output=True, text=True).stdout.strip().strip(',')); assert c == n, (tipo, a, c, n)
    open(o + '.ok', 'w').close(); return o
tipo = lambda e: 'r' if e.get('rip') else 'k' if e.get('clip') else 'f'
def combacia(out):                                         # il file prende il suo nome solo se audio e video durano uguale
    d = [float(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=duration', '-of', 'csv=p=0', out + '.n.mp4'], capture_output=True, text=True).stdout.replace(',', ' ').split()]
    assert len(d) == 2 and abs(d[0] - d[1]) < .1, ('audio e video non durano uguale', d); os.replace(out + '.n.mp4', out)
def unisci(G, suoni, out, *enc):
    with ThreadPoolExecutor(4) as ex: L = list(ex.map(rendi, G))
    open(LAV + '/l.txt', 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in L)); ff('-f', 'concat', '-safe', 0, '-i', LAV + '/l.txt', '-i', suoni, '-map', '0:v', '-map', '1:a', *enc, '-movflags', '+faststart', out + '.n.mp4'); combacia(out)

if __name__ == '__main__':
    nf = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', V], capture_output=True, text=True).stdout.strip().strip(','))
    dur = audio(); fine = min(round(dur * F), nf)
    for p in P: print(f"{int(p['s'] // 60)}:{p['s'] % 60:04.1f}  evento {p['n']}  {p['d'] / F:.1f}s")
    print('durata finale', round(nuovo(fine) / F + CODA, 1))
    def scaletta(a, b):                                    # pezzi a griglia fissa: se togli un evento si rifa' solo quello che lo tocca
        G, q = [], a
        for p in [p for p in P if a < p['f'] < b] + [dict(f=b, e=None)]:
            t = [q] + [x for x in range((q // 2400 + 1) * 2400, p['f'], 2400)] + [p['f']]; G += [('v', x, y) for x, y in zip(t, t[1:]) if y > x]; q = p['f']
            if p['e']: G.append((tipo(p['e']), p['f'], p))
        return G
    if '--prova' in sys.argv:                              # un tratto continuo, come nel video vero
        a, b = (round(x * F) for x in C['PROVA']); b = min(b, fine); w = wave.open(LAV + '/mix.wav'); o = wave.open(LAV + '/mixp.wav', 'wb'); o.setparams(w.getparams())
        w.setpos(round(nuovo(a) / F * R)); o.writeframes(w.readframes(round((b - a + sum(p['d'] for p in P if a < p['f'] < b)) / F * R))); o.close()
        unisci(scaletta(a, b), LAV + '/mixp.wav', LAV + '/PROVA.mp4', '-vf', 'scale=1280:720', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-c:a', 'aac', '-b:a', '192k'); print(LAV + '/PROVA.mp4')
    elif '--solo-audio' in sys.argv:                       # cambia il suono nel video gia' montato, senza rifare le immagini
        if os.path.exists(C['OUT']): ff('-i', C['OUT'], '-i', LAV + '/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', C['OUT'] + '.n.mp4'); combacia(C['OUT']); print(C['OUT'])
    else:
        G = scaletta(0, fine) + ([('c', fine - 5, round(CODA * F))] if CODA else [])
        unisci(G, LAV + '/mix.wav', C['OUT'], '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k'); print(C['OUT'])
