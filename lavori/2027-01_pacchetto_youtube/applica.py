"""Applica il pacchetto a un video. Uso: python3 applica.py <scaletta.json> <live.mp4> <cartella_lavoro> <uscita.mp4>
Tutti i tempi della scaletta sono quelli della LIVE (secondi o h:mm:ss.d); i tagli si montano nell'ordine scritto, anche fuori cronologia.
Ogni segmento si rende da solo e poi si incollano: se si interrompe, rilanciando riparte dai segmenti gia' fatti."""
import hashlib, json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
PIANO = "--piano" in sys.argv      # solo controllo veloce: tempi, strisce e audio, senza video
sc, LIVE, LAV, USC = [x for x in sys.argv[1:] if x != "--piano"][:4]; os.makedirs(LAV, exist_ok=True); os.environ["LAVORO"] = os.path.abspath(LAV)
import cv2, numpy as np
import anima, prepara
from fermi import LW, LH, CW, CH
QUI = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(sc))
C709 = "scale=out_color_matrix=bt709:out_range=tv"
X264 = ["-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
fot = lambda x: round(x*60)/60                # tutto cade su un fotogramma intero
def sec(t):
    if isinstance(t, (int, float)): return float(t)
    s = 0
    for x in t.split(":"): s = s*60 + float(x)
    return s
AP = 123/60 if "apertura" in P else 0         # la live parte quando lo scontrino si strappa
LENTO, ENTRA, ESCE = .5, 6, 4                 # zaza: meta' velocita', zoom in 6 e out 4 fotogrammi
tagli = [(sec(a), sec(a)+fot(sec(b)-sec(a))) for a, b in P["tagli"]]
def taglio_di(t, n=None):
    "l'ultimo taglio che contiene t: l'anticipo d'apertura non ruba nomi, frasi e zaza cam ('nel_taglio' per scegliere, da 1)"
    if n: return n-1
    q = [i for i, (a, b) in enumerate(tagli) if a <= t < b]
    return q[-1] if q else None

linea = []; T = AP
tiri = {}
for z in P.get("zaza", []):
    t = sec(z["da"]); i = taglio_di(t, z.get("nel_taglio"))
    if i is None: print(f"zaza cam {z['da']}: fuori dai tagli, saltata")
    else: tiri.setdefault(i, []).append((tagli[i][0]+fot(t-tagli[i][0]), fot(z.get("dura", 3.4))))
for i, (a, b) in enumerate(tagli):
    for z, d in sorted(tiri.get(i, [])):
        if z > a: linea.append(("live", a, z, T, i)); T += z-a
        linea.append(("zaza", z, d, T, i)); T += d; a = z
    linea.append(("live", a, b, T, i)); T += b-a
TOT = T
def dove(c):
    t = sec(c["a"]); i = taglio_di(t, c.get("nel_taglio"))
    for k, a, b, t0, j in linea:
        if k == "live" and i == j and a <= t < b: return t0 + fot(t-a)
    print(f"{c}: fuori dai tagli, saltato"); return None

def guarda(a, b):
    "riconosce da sola la minicam (c'e'/non c'e') e i momenti col telefono girato"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b-a:.3f}", "-i", LIVE, "-vf", "fps=10,scale=640:360:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    F = np.frombuffer(raw, "uint8").reshape(-1, 360, 640).astype(int)
    giu, su = F[:, 265:267, 5:166].mean((1, 2)), F[:, 259:261, 5:166].mean((1, 2)); dn, fu = F[:, 275:355, 168:170].mean((1, 2)), F[:, 275:355, 174:177].mean((1, 2))
    chiari = (su > 45) | (fu > 45); voti = ((su-giu > 20) | (fu-dn > 20))[chiari]
    cam = bool(voti.mean() > .5) if len(voti) > 3 else None
    nero = (np.percentile(F[:, 8:252, 8:212].reshape(len(F), -1), 99.5, 1) < 24) & (np.percentile(F[:, 8:350, 428:632].reshape(len(F), -1), 99.5, 1) < 24) & (F[:, :, 225:415].mean((1, 2)) > 22)
    st, i = [], 0
    while i < len(nero):
        if nero[i]:
            j = i
            while j < len(nero) and nero[j]: j += 1
            if j-i >= 3: st.append((0 if i == 0 else i/10-.05, b-a+1 if j == len(nero) else j/10-.05))
            i = j
        i += 1
    return cam, st

def zaza_video(z, d, out):
    "minicam -> sorveglianza a tutto schermo, con zoom secco dentro e fuori sulla cornice"
    n = round(d*60); x, y, w, h = prepara.CAM
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{z:.3f}", "-i", LIVE, "-vf", "fps=60:start_time=0", "-frames:v", str(n//2+2), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    F = np.frombuffer(raw, "uint8").reshape(-1, 720, 1280, 3)
    hi = float(np.median([np.percentile(cv2.cvtColor(f[y+1:y+h, x:x+w], cv2.COLOR_RGB2GRAY)/255, 99.3) for f in F[::10]]))
    S = [cv2.cvtColor(cv2.imread(f"{LAV}/{k}.png", -1), cv2.COLOR_BGRA2RGBA) for k in ("cornice", "cam")]
    def quadro(f):
        q = np.zeros((1080, 1920, 3)); q[:LH, :LW] = cv2.resize(f, (LW, LH), interpolation=cv2.INTER_CUBIC)
        for s in S: a = s[..., 3:]/255.; q = q*(1-a) + s[..., :3]*a
        return q.astype("uint8")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "60", "-i", "-", "-vf", C709, "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", *X264, out], stdin=subprocess.PIPE)
    r = np.random.default_rng(7)
    for i in range(n):
        f = F[min(int(i*LENTO), len(F)-1)]
        if i % 2 == 0: s = prepara.sorveglianza_np(f[y+1:y+h, x:x+w], hi, r, i/60)
        k = (i+1)/ENTRA if i < ENTRA else (n-i)/ESCE if i >= n-ESCE else 1
        if k < 1:
            k = 1-(1-k)**2; W2, H2 = round(CW+(1920-CW)*k), round(CH+(1080-CH)*k); y0 = round((LH-CH)*(1-k))
            q = quadro(f if i < ENTRA else F[0]); H2 = min(H2, 1080-y0); q[y0:y0+H2, :W2] = cv2.resize(s, (W2, H2), interpolation=cv2.INTER_AREA); o = q
        else: o = s
        ff.stdin.write(o.tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit("errore zaza cam")

def fatto(chiave, out):
    "salta il lavoro se l'uscita c'e' gia' ed e' stata fatta con gli stessi parametri e lo stesso codice"
    cod = b"".join(open(f"{QUI}/{f}.py", "rb").read() for f in ("fermi", "anima", "applica", "prepara"))
    h = hashlib.sha1(cod + json.dumps(chiave, sort_keys=True).encode()).hexdigest(); f = out + ".ok"
    return h, os.path.exists(out) and os.path.exists(f) and open(f).read() == h
def lavoro(j):
    h, ok = fatto([j, P["titolo"], P.get("foto")], j[2] if j[0] == "an" else j[3])
    if ok: return
    if j[0] == "zv": zaza_video(*j[1:])
    else: anima.rendi(j[1], j[2], **j[3])
    open((j[2] if j[0] == "an" else j[3]) + ".ok", "w").write(h)

def segmento(g):
    k, a, n, t0, cam, strisce, sopra, out = g; d = n/60; inp, fc = [], []; m = 0
    h, ok = fatto([g, P["titolo"], P.get("foto")], out)
    if ok: return
    def ing(*x):
        nonlocal m; inp.extend(x); m += 1; return m-1
    if k == "nero": ing("-f", "lavfi", "-i", "color=0x0E0E0E:s=1920x1080:r=60"); fc.append("[0]setsar=1,format=yuv420p[b0]")
    elif k == "zaza": ing("-i", a); fc.append("[0]setsar=1,format=yuv420p[b0]")
    else:
        ing("-ss", f"{a:.3f}", "-t", f"{d+.1:.3f}", "-i", LIVE)
        fc.append(f"[0:v]fps=60:start_time=0,scale={LW}:{LH}:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,unsharp=5:5:0.5,noise=alls=4:allf=t,pad=1920:1080:0:0,setsar=1,tpad=stop_mode=clone:stop=30[l]"); u = "l"
        fissi = ([("strisce", "+".join(f"between(t,{x:.3f},{y:.3f})" for x, y in strisce))] if strisce else []) + [("cornice", None)] + ([("cam", None)] if cam else [])
        for q, (f, en) in enumerate(fissi):
            i = ing("-i", f"{LAV}/{f}.png"); e = f":enable='{en}'" if en else ""
            fc.append(f"[{i}]{C709},format=yuva420p[f{q}];[{u}][f{q}]overlay=0:0{e}[g{q}]"); u = f"g{q}"
        fc.append(f"[{u}]format=yuv420p[b0]")
    u = "b0"
    for q, (f, t, l) in enumerate(sopra):
        da = t-t0; i = ing(*(["-ss", f"{-da:.4f}"] if da < 0 else ["-itsoffset", f"{da:.4f}"]), "-i", f)
        fc.append(f"[{i}]{C709},format=yuva420p[k{q}];[{u}][k{q}]overlay=0:0:eof_action=pass:enable='between(t,{max(da,0):.4f},{da+l-.004:.4f})'[o{q}]"); u = f"o{q}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", f"[{u}]", "-frames:v", str(n), "-r", "60", "-c:v", "libx264", "-preset", P.get("preset", "veryfast"), "-crf", "19", "-maxrate", P.get("maxrate", "16M"), "-bufsize", "32M", *X264, "-video_track_timescale", "60000", out], check=True, stdin=subprocess.DEVNULL)
    open(out + ".ok", "w").write(h)

def main():
    tit = P["titolo"]; anima.cornice(tit, LAV)
    if not os.path.exists(f"{QUI}/grafica/grana.png"): prepara.grana(f"{QUI}/grafica/grana.png")
    for k, v in P.get("foto", {}).items():
        prepara.fotogramma(LIVE, sec(v), f"{LAV}/{k}.png"); prepara.retino(f"{LAV}/{k}.png", f"{LAV}/{k}_r.png")
    lav, sopra, suoni = [], [], []              # sopra = (file, inizio, durata, solo_zaza)   suoni = (nome, inizio)
    def pezzo(tipo, t, lung, **par):
        o = f"{LAV}/{len(sopra):03d}_{tipo}.mov"; lav.append(("an", tipo, o, par)); sopra.append((o, t, lung, tipo == "zaza"))
    if AP: pezzo("apertura", 0, 2.5, titolo=tit, **P["apertura"]); suoni += [("stampa_lunga", .05), ("strappo", 2.0)]
    cap = [(t, c) for c in P.get("capitoli", []) if (t := dove(c)) is not None]
    for (x, c), (y, e) in zip(sorted(cap, key=lambda q: q[0]), sorted(cap, key=lambda q: q[0])[1:]):
        if y-x < 90: print(f"attenzione: capitoli «{c['titolo']}» e «{e['titolo']}» a soli {y-x:.0f} s")
    for t, c in cap: pezzo("capitolo", t, 2.2, n=c["n"], titolo=c["titolo"], foto=c["foto"]); suoni += [("stampa_media", t), ("strappo", t+1.85)]
    for c in P.get("nomi", []):
        if (t := dove(c)) is not None: pezzo("nome", t, 3.2, voce=c["voce"]); suoni += [("stampa_corta", t)]
    for c in P.get("frasi", []):
        if (t := dove(c)) is not None: pezzo("frase", t, c["dura"], righe=c["testo"], dur=c["dura"]); suoni += [("stampa_corta", t)]
    zv = {}
    for k, a, d, t0, _ in linea:
        if k != "zaza": continue
        o = f"{LAV}/zaza_{len(zv)}.mp4"; zv[t0] = o; lav.append(("zv", a, d, o)); u = d-(ENTRA+ESCE)/60
        pezzo("zaza", t0+ENTRA/60, u, dur=u, ora=P.get("ora_inizio", 0)+a, lento=LENTO); suoni += [("scatto", t0), ("scatto", t0+d-.05)]
    if f := P.get("chiusura"): dd = f.get("dura", 6); pezzo("chiusura", TOT-dd, dd, altro=f["altro"], foto=f["foto"], dur=dd); suoni += [("stampa_lunga", TOT-dd)]
    print(f"{len(tagli)} tagli, {len(zv)} zaza cam, {int(TOT//60)}:{TOT%60:04.1f} in tutto", flush=True)
    vive = [l for l in linea if l[0] == "live"]
    with ThreadPoolExecutor(3) as ex: visti = dict(zip([l[3] for l in vive], ex.map(lambda l: guarda(l[1], l[2]), vive)))
    if not PIANO:
        with ProcessPoolExecutor(3) as ex: list(ex.map(lavoro, lav))

    # --- segmenti video
    G = [("nero", None, round(AP*60), 0, False, [], [s[:3] for s in sopra if s[1] < AP and not s[3]], f"{LAV}/seg_000.mp4")] if AP else []
    forza = P.get("minicam"); ultima = True
    for k, a, b, t0, _ in linea:
        d = b if k == "zaza" else b-a; sp = [s[:3] for s in sopra if s[1] < t0+d-.004 and s[1]+s[2] > t0+.004 and s[3] == (k == "zaza")]; st = []; cam = False
        if k == "live":
            cam, st = visti[t0]; cam = ultima if cam is None else cam; ultima = cam
            if forza is not None: cam = any(sec(x) <= a < sec(y) for x, y in forza)
            if st: print(f"telefono girato a {a:.1f}: " + ", ".join(f"{a+x:.1f}-{min(a+y, b):.1f}" for x, y in st), flush=True)
        G.append((k, zv[t0] if k == "zaza" else a, round(d*60), t0, cam, st, sp, f"{LAV}/seg_{len(G):03d}.mp4"))
    if PIANO:
        for g in G: print(f"  {int(g[3]//60):2d}:{g[3]%60:05.2f}  {g[0]:5s} live {g[1] if g[0] == 'live' else ''}  {g[2]/60:.2f} s  minicam {'si' if g[4] else 'no'}  sopra: {', '.join(os.path.basename(x[0])[4:-4] for x in g[6])}")
    else:
      with ThreadPoolExecutor(2) as ex:
        for i, _ in enumerate(ex.map(segmento, G), 1): print(f"  segmento {i}/{len(G)}", flush=True)
    open(f"{LAV}/lista.txt", "w").write("".join(f"file '{os.path.abspath(g[7])}'\n" for g in G))

    # --- audio in un colpo solo, poi si incolla
    inp, fc, cv = [], [], ""; n = 0; vol = P.get("volume_db", 0)
    def ing(*x):
        nonlocal n; inp.extend(x); n += 1; return n-1
    if AP: i = ing("-f", "lavfi", "-t", f"{AP:.4f}", "-i", "anullsrc=r=48000:cl=stereo"); fc.append(f"[{i}]anull[a_]"); cv = "[a_]"
    for q, (k, a, b, t0, _) in enumerate(linea):
        if k == "live":
            d = b-a; i = ing("-vn", "-ss", f"{a:.3f}", "-t", f"{d+.1:.3f}", "-i", LIVE)
            fine = f"afade=t=out:st={d-1.5:.3f}:d=1.5" if q == len(linea)-1 else f"afade=t=out:st={d-.006:.3f}:d=0.006"
            fc.append(f"[{i}:a]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,apad,atrim=end_sample={round(d*48000)},asetpts=PTS-STARTPTS,volume={vol}dB,afade=t=in:d=0.006,{fine}[a{q}]")
        else: i = ing("-i", f"{QUI}/suoni/pace_dei_sensi.wav"); fc.append(f"[{i}]atrim=end_sample={round(b*48000)},afade=t=in:d=0.01,afade=t=out:st={b-.01:.3f}:d=0.01[a{q}]")
        cv += f"[a{q}]"
    fc.append(f"{cv}concat=n={len(linea)+bool(AP)}:v=0:a=1[s0]"); am = "[s0]"
    for j, (s, t) in enumerate(suoni): i = ing("-i", f"{QUI}/suoni/{s}.wav"); fc.append(f"[{i}]adelay={round(t*1000)}:all=1[x{j}]"); am += f"[x{j}]"
    fc.append(f"{am}amix=inputs={len(suoni)+1}:normalize=0:duration=first,alimiter=limit=0.85:level=0[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[out]", "-c:a", "pcm_s16le", f"{LAV}/audio.wav"], check=True, stdin=subprocess.DEVNULL)
    if PIANO: return print(f"piano a posto, audio di prova: {LAV}/audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{LAV}/lista.txt", "-i", f"{LAV}/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", USC], check=True, stdin=subprocess.DEVNULL)
    print(f"fatto: {USC} ({TOT:.1f} s)")
if __name__ == "__main__": main()
