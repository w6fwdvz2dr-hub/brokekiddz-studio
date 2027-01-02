"""Applica il pacchetto a un video. Uso: python3 applica.py <scaletta.json> <live.mp4> <cartella_lavoro> <uscita.mp4>
Tutti i tempi della scaletta sono quelli della LIVE (h:mm:ss.d): lo script li sposta da solo dopo apertura e zaza cam."""
import json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
sc, LIVE, LAV, USC = sys.argv[1:5]; os.makedirs(LAV, exist_ok=True); os.environ["LAVORO"] = os.path.abspath(LAV)
import cv2, numpy as np
import anima, prepara
QUI = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(sc))
def sec(t):
    if isinstance(t, (int, float)): return float(t)
    s = 0
    for x in t.split(":"): s = s*60 + float(x)
    return s
AP = 2.05 if "apertura" in P else 0          # la live parte quando lo scontrino si strappa
LENTO, ENTRA, ESCE = .5, 6, 4                 # zaza: meta' velocita', zoom in 6 e out 4 fotogrammi
tagli = [(sec(a), sec(b)) for a, b in P["tagli"]]
tiri = sorted((sec(z["da"]), z.get("dura", 3.4)) for z in P.get("zaza", []))

# --- linea del tempo: pezzi di live interrotti dalle zaza cam
linea = []; T = AP
for a, b in tagli:
    for z, d in [q for q in tiri if a < q[0] < b]:
        linea.append(("live", a, z, T)); T += z-a; linea.append(("zaza", z, d, T)); T += d; a = z
    linea.append(("live", a, b, T)); T += b-a
TOT = T
def dove(t):
    for k, a, b, t0 in linea:
        if k == "live" and a <= t < b: return t0 + t - a
    raise SystemExit(f"il tempo {t} non e' dentro ai tagli")

def zaza_video(z, d, out):
    "minicam -> sorveglianza a tutto schermo, con zoom secco dentro e fuori sulla cornice"
    n = round(d*60); x, y, w, h = prepara.CAM
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(z), "-i", LIVE, "-frames:v", str(n//2+2), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    F = np.frombuffer(raw, "uint8").reshape(-1, 720, 1280, 3)
    hi = float(np.median([np.percentile(cv2.cvtColor(f[y+1:y+h, x:x+w], cv2.COLOR_RGB2GRAY)/255, 99.3) for f in F[::10]]))
    cor = cv2.cvtColor(cv2.imread(f"{LAV}/cornice.png", -1), cv2.COLOR_BGRA2RGBA); al = cor[..., 3:]/255.
    def quadro(f):
        q = np.zeros((1080, 1920, 3)); q[:900, :1600] = cv2.resize(f, (1600, 900), interpolation=cv2.INTER_CUBIC); return (q*(1-al) + cor[..., :3]*al).astype("uint8")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "60", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    r = np.random.default_rng(7)
    for i in range(n):
        f = F[min(int(i*LENTO), len(F)-1)]
        if i % 2 == 0: s = prepara.sorveglianza_np(f[y+1:y+h, x:x+w], hi, r, i/60)
        k = (i+1)/ENTRA if i < ENTRA else (n-i)/ESCE if i >= n-ESCE else 1
        if k < 1:
            k = 1-(1-k)**2; W2, H2 = round(430+1490*k), round(243+837*k); y0 = round(657*(1-k))
            q = quadro(f if i < ENTRA else F[0]); q[y0:y0+H2, :W2] = cv2.resize(s, (W2, H2), interpolation=cv2.INTER_AREA)[:1080-y0]; o = q
        else: o = s
        ff.stdin.write(o.tobytes())
    ff.stdin.close(); ff.wait()

def lavoro(j):
    if j[0] == "zv": zaza_video(*j[1:])
    else: anima.rendi(j[1], j[2], **j[3])

def main():
    tit = P["titolo"]; anima.cornice(tit, f"{LAV}/cornice.png"); prepara.grana(f"{QUI}/grafica/grana.png") if not os.path.exists(f"{QUI}/grafica/grana.png") else None
    for k, v in P.get("foto", {}).items():
        prepara.fotogramma(LIVE, sec(v), f"{LAV}/{k}.png"); prepara.retino(f"{LAV}/{k}.png", f"{LAV}/{k}_r.png")
    lav, sopra, suoni = [], [], []              # sopra = (file, inizio, durata)   suoni = (nome, inizio)
    def pezzo(tipo, t, lung, **par):
        o = f"{LAV}/{len(sopra):02d}_{tipo}.mov"; lav.append(("an", tipo, o, par)); sopra.append((o, t, lung))
    if AP: pezzo("apertura", 0, 2.5, titolo=tit, **P["apertura"]); suoni += [("stampa_lunga", .05), ("strappo", 2.0)]
    for c in P.get("capitoli", []):
        t = dove(sec(c["a"])); pezzo("capitolo", t, 2.2, n=c["n"], titolo=c["titolo"], foto=c["foto"]); suoni += [("stampa_media", t), ("strappo", t+1.85)]
    for c in P.get("nomi", []): t = dove(sec(c["a"])); pezzo("nome", t, 3.2, voce=c["voce"]); suoni += [("stampa_corta", t)]
    for c in P.get("frasi", []): t = dove(sec(c["a"])); pezzo("frase", t, c["dura"], righe=c["testo"], dur=c["dura"]); suoni += [("stampa_corta", t)]
    zv = []
    for k, a, d, t0 in linea:
        if k != "zaza": continue
        o = f"{LAV}/zaza_{len(zv)}.mp4"; zv.append(o); lav.append(("zv", a, d, o)); g = P.get("ora_inizio", 0)+a
        pezzo("zaza", t0+ENTRA/60, d-(ENTRA+ESCE)/60, dur=d-(ENTRA+ESCE)/60, ora=g, lento=LENTO); suoni += [("scatto", t0), ("scatto", t0+d-.05)]
    fine = P.get("chiusura")
    if fine: dd = fine.get("dura", 6); pezzo("chiusura", TOT-dd, dd, altro=fine["altro"], foto=fine["foto"], dur=dd); suoni += [("stampa_lunga", TOT-dd)]
    with ProcessPoolExecutor(3) as ex: list(ex.map(lavoro, lav))

    # --- montaggio in un passaggio
    inp, fc, cv, ca = [], [], "", ""; n = 0
    def ing(*a): 
        nonlocal n; inp.extend(a); n += 1; return n-1
    if AP:
        v = ing("-f", "lavfi", "-t", str(AP), "-i", "color=0x0E0E0E:s=1920x1080:r=60"); m = ing("-f", "lavfi", "-t", str(AP), "-i", "anullsrc=r=48000:cl=stereo")
        fc += [f"[{v}]format=yuv420p,setsar=1[v0]", f"[{m}]anull[a0]"]; cv += "[v0][a0]"
    k0 = 1; iz = 0; co = ing("-i", f"{LAV}/cornice.png"); vol = P.get("volume_db", 0)
    nl = sum(1 for l in linea if l[0] == "live"); fc.append(f"[{co}]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,split={nl}" + "".join(f"[c{i}]" for i in range(nl))); il = 0
    for k, a, b, t0 in linea:
        if k == "live":
            d = b-a; i = ing("-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", LIVE)
            fc.append(f"[{i}:v]fps=60,scale=1600:900:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,unsharp=5:5:0.5,noise=alls=4:allf=t,pad=1920:1080:0:0,setsar=1[l{i}];[l{i}][c{il}]overlay=0:0:format=auto,trim=duration={d:.4f},setpts=PTS-STARTPTS,format=yuv420p[v{k0}]"); il += 1
            f = f",afade=t=out:st={d-1.5:.3f}:d=1.5" if (k, a, b, t0) == linea[-1] else f",afade=t=out:st={d-.006:.3f}:d=0.006"
            fc.append(f"[{i}:a]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,apad,atrim=duration={d:.4f},asetpts=PTS-STARTPTS,volume={vol}dB,afade=t=in:d=0.006{f}[a{k0}]")
        else:
            i = ing("-i", zv[iz]); m = ing("-i", f"{QUI}/suoni/pace_dei_sensi.wav"); iz += 1
            fc += [f"[{i}]setsar=1,format=yuv420p[v{k0}]", f"[{m}]atrim=duration={b:.4f},afade=t=in:d=0.01,afade=t=out:st={b-.01:.3f}:d=0.01[a{k0}]"]
        cv += f"[v{k0}][a{k0}]"; k0 += 1
    fc.append(f"{cv}concat=n={cv.count('[v')}:v=1:a=1[b0][s0]"); u = "b0"
    for j, (o, t, d) in enumerate(sopra):
        i = ing("-itsoffset", f"{t:.4f}", "-i", o); fc.append(f"[{i}]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[k{j}];[{u}][k{j}]overlay=0:0:eof_action=pass:enable='between(t,{t:.4f},{t+d:.4f})'[b{j+1}]"); u = f"b{j+1}"
    am = "[s0]"
    for j, (s, t) in enumerate(suoni):
        i = ing("-i", f"{QUI}/suoni/{s}.wav"); fc.append(f"[{i}]adelay={round(t*1000)}:all=1[x{j}]"); am += f"[x{j}]"
    fc.append(f"{am}amix=inputs={len(suoni)+1}:normalize=0:duration=first,alimiter=limit=0.85:level=0[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *inp, "-filter_complex", ";".join(fc), "-map", f"[{u}]", "-map", "[out]", "-t", f"{TOT:.3f}", "-c:v", "libx264", "-preset", P.get("preset", "veryfast"), "-crf", "19", "-maxrate", P.get("maxrate", "16M"), "-bufsize", "32M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", USC], check=True, stdin=subprocess.DEVNULL)
    print(f"fatto: {USC} ({TOT:.1f} s)")
if __name__ == "__main__": main()
