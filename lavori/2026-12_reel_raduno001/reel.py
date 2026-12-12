"""Reel verticali 1080x1920 dal videoclip «nella mia città» (raduno 001).
Uso: python3 reel.py /percorso/raduno.mov [01_skunk 02_dearwave ...]
Una strofa per voce. Crop 9:16 statico per inquadratura, centrato sul volto più grande.
Durante il nome in sovrimpressione: fotogramma 16:9 intero su nero (il nome non si taglia).
"""
import sys, os, subprocess, statistics, cv2

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
TMP = os.path.join(OUT, "_pezzi")
os.makedirs(TMP, exist_ok=True)
FPS = 30
W4, H4 = 3840, 2160
CW = round(H4 * 9 / 16)  # 1215

CUTS = [float(x) for x in open(os.path.join(os.path.dirname(SRC), "cuts.txt")).read().split()]

# nome: (inizio, fine, finestra nome 16:9, sostituzioni video {(da,a): sorgente_inizio})
REELS = {
    "01_skunk":    (41.34, 82.74, (41.34, 44.80), {}),
    "02_dearwave": (82.74, 112.00, (82.74, 87.54), {}),
    "03_clod":     (112.00, 154.92, (112.00, 115.80), {}),
    # 178.94-180.80: inquadratura con sigaretta -> folla al tramonto, audio intatto
    "04_ace":      (154.92, 186.12, (154.92, 159.30), {(178.94, 180.80): 146.00}),
}
# centro del crop forzato (x su 3840) per inquadrature dove il rilevatore sbaglia: {inizio sorgente: x}
FORCE_X = {169.72: 2050}

face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
cap = cv2.VideoCapture(SRC)


def face_x(t0, t1):
    xs = []
    for k in (0.2, 0.5, 0.8):
        cap.set(cv2.CAP_PROP_POS_MSEC, (t0 + (t1 - t0) * k) * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        sm = cv2.resize(fr, (1280, 720))
        g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
        f = face.detectMultiScale(g, 1.1, 6, minSize=(40, 40))
        if len(f):
            x, y, w, h = max(f, key=lambda r: r[2] * r[3])
            xs.append((x + w / 2) * 3)
    return statistics.median(xs) if xs else W4 / 2


def pieces(a, b, win, subs):
    pts = sorted({a, b, win[1]} | {c for c in CUTS if a < c < b} | {t for s in subs for t in s})
    out = []
    for s, e in zip(pts, pts[1:]):
        if e - s < 0.02:
            continue
        src = s
        for (ra, rb), rs in subs.items():
            if ra <= s < rb:
                src = rs + (s - ra)
        mode = "box" if s < win[1] and e <= win[1] + 0.01 and s >= win[0] else "crop"
        out.append((s, e, src, mode))
    return out


for name, (a, b, win, subs) in [(k, v) for k, v in REELS.items() if len(sys.argv) < 3 or k in sys.argv[2:]]:
    lst = []
    done = 0
    for i, (s, e, src, mode) in enumerate(pieces(a, b, win, subs)):
        n = round((e - a) * FPS) - done
        done += n
        if mode == "box":
            vf = "scale=1080:-2,pad=1080:1920:0:(oh-ih)/2:color=0x0E0E0E"
        else:
            cx = FORCE_X.get(round(src, 2)) or face_x(src, src + (e - s))
            x0 = int(min(max(cx - CW / 2, 0), W4 - CW))
            vf = f"crop={CW}:{H4}:{x0}:0,scale=1080:1920"
        p = os.path.join(TMP, f"{name}_{i:02d}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{src:.3f}", "-i", SRC, "-an",
                        "-vf", vf + f",fps={FPS},format=yuv420p", "-frames:v", str(n),
                        "-c:v", "libx264", "-crf", "19", "-preset", "medium", p], check=True)
        lst.append(f"file '{p}'")
        print(name, i, f"{s:.2f}-{e:.2f}", mode, n)
    open(os.path.join(TMP, name + ".txt"), "w").write("\n".join(lst))
    dur = done / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                    os.path.join(TMP, name + ".txt"), "-ss", f"{a:.3f}", "-t", f"{dur:.3f}", "-i", SRC,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", f"afade=t=in:d=0.08,afade=t=out:st={dur-0.5:.3f}:d=0.5",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
                    os.path.join(OUT, f"reel_{name}.mp4")], check=True)
    print("OK", name, f"{dur:.2f}s")
