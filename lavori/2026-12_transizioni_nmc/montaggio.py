#!/usr/bin/env python3
"""Transizioni "nella mia città" fatte col girato vero (niente AI).

ace:      colpo a destra sul raduno (striscione B* vero) -> Ace
skunk:    dentro la mano di Skunk al raduno -> fuori dalla mano al parco

clod:     spinta sul campanile -> dentro la bandiera vera broke kiddz (0:12.92) -> fuori su CLOD
dearwave: colpo in su dal raduno fino al cielo -> colpo in giù sulla statua

Ogni clip copre 2 s dell'originale con lo stesso timecode (si sostituisce 1:1, la musica resta a tempo).
Uso: python3 montaggio.py <nella_mia_citta.mov> <cartella uscita>
"""
import sys, os, subprocess
import numpy as np
import cv2

SRC, OUT = sys.argv[1], sys.argv[2]
FPS, W, H = 50, 3840, 2160
os.makedirs(OUT, exist_ok=True)


def leggi(t0, n):
    """n fotogrammi 4K dall'originale a partire da t0 (s)."""
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", SRC, "-frames:v", str(n),
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return list(np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3))


def vista(im, scala=1.0, ay=0.5, ax=0.5, vblur=0, zblur=0.0, cielo=0.0, colore=None, hblur=0, dx=0):
    """Zoom ancorato (ax, ay), mosso verticale (px), mosso di zoom, mescolanza col colore del cielo."""
    def zoom(s):
        cw, ch = int(W / s), int(H / s)
        x0 = int((W - cw) * ax)
        y0 = int((H - ch) * ay)
        return cv2.resize(im[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
    if zblur > 0:
        acc = np.zeros((H, W, 3), np.float32)
        k = 6
        for j in range(k):
            acc += zoom(scala * (1 + zblur * 0.06 * j)).astype(np.float32)
        out = acc / k
    else:
        out = zoom(scala).astype(np.float32)
    if dx:
        out = np.roll(out, int(dx), axis=1)
    if hblur > 1:
        out = cv2.blur(out, (int(hblur) | 1, 1))
    if vblur > 1:
        kv = int(vblur) | 1
        out = cv2.blur(out, (1, kv))
    if cielo > 0:
        out = out * (1 - cielo) + np.array(colore, np.float32) * cielo
    return np.clip(out, 0, 255).astype(np.uint8)


def ease_in(p):
    return p * p


def ease_out(p):
    return 1 - (1 - p) ** 2


def scrivi(frames, path):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-an", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    p.wait()
    print("  ->", path)


def clod():
    T0 = 111.0
    base = leggi(T0, 100)
    # bandiera vera al contrario: il telo col disegno broke kiddz entra e copre il quadro
    flag = leggi(12.92, 17)[::-2]            # 13.24 -> 12.92, un fotogramma si' e uno no
    out = []
    for i, im in enumerate(base):
        t = T0 + i / FPS
        if 111.80 <= t < 111.94:                      # spinta dentro al campanile
            p = ease_in((t - 111.80) / 0.14)
            out.append(vista(im, 1 + 0.4 * p, ay=0.45, zblur=p))
        elif 111.94 <= t < 112.12:                    # la bandiera vera passa e copre
            j = min(int(round((t - 111.94) * FPS)), len(flag) - 1)
            q = j / (len(flag) - 1)
            f = vista(flag[j], 1.0 + 0.12 * q, zblur=0.4)
            if j == 0:
                f = cv2.addWeighted(f, 0.55, vista(base[i - 1], 1.4, ay=0.45, zblur=1), 0.45, 0)
            out.append(f)
        elif 112.12 <= t < 112.40:                    # fuori, su CLOD
            p = ease_out((t - 112.12) / 0.28)
            f = vista(im, 1.35 - 0.35 * p, zblur=1 - p)
            if t < 112.14:
                f = cv2.addWeighted(f, 0.5, vista(flag[-1], 1.12, zblur=0.4), 0.5, 0)
            out.append(f)
        else:
            out.append(im)
    scrivi(out, os.path.join(OUT, "clod_bandiera_vera.mp4"))


def dearwave():
    T0 = 80.2
    base = leggi(T0, 100)
    out = []
    for i, im in enumerate(base):
        t = T0 + i / FPS
        if 80.90 <= t < 81.20:                        # colpo in su verso il cielo
            p = ease_in((t - 80.90) / 0.30)
            cielo = im[: H // 8].reshape(-1, 3).mean(0)
            out.append(vista(im, 1 + 0.6 * p, ay=0.0, vblur=600 * p, cielo=0.4 * p, colore=cielo))
        elif 81.20 <= t < 81.56:                      # colpo in giù sulla statua
            p = ease_out((t - 81.20) / 0.36)
            cielo = im[: H // 8].reshape(-1, 3).mean(0)
            out.append(vista(im, 1.6 - 0.6 * p, ay=0.0 + 0.5 * p, vblur=600 * (1 - p),
                             cielo=0.4 * (1 - p), colore=cielo))
        else:
            out.append(im)
    scrivi(out, os.path.join(OUT, "dearwave_statua_montaggio.mp4"))


def ace():
    """Colpo orizzontale verso destra dal raduno (passa sullo striscione B* vero) ad Ace."""
    T0 = 154.4
    base = leggi(T0, 100)
    out = []
    for i, im in enumerate(base):
        t = T0 + i / FPS
        if 155.12 <= t < 155.40:                      # la camera scappa a destra
            p = ease_in((t - 155.12) / 0.28)
            out.append(vista(im, 1 + 0.5 * p, ax=1.0, ay=0.35, hblur=700 * p, dx=-int(900 * p)))
        elif 155.40 <= t < 155.72:                    # arriva da sinistra su Ace
            p = ease_out((t - 155.40) / 0.32)
            out.append(vista(im, 1.5 - 0.5 * p, ax=0.0 + 0.5 * p, hblur=700 * (1 - p),
                             dx=int(900 * (1 - p))))
        else:
            out.append(im)
    scrivi(out, os.path.join(OUT, "ace_colpo_striscione.mp4"))


# scritta SKUNK impressa nell'export: zona da pulire nei fotogrammi che si muovono
TIT = (180, 1500, 1760, 2010)   # x0, y0, x1, y1 su 3840x2160


def senza_scritta(im):
    """Riempie la zona della scritta con i colori intorno, molto morbidi (sparisce nel mosso)."""
    x0, y0, x1, y1 = TIT
    q = 8
    small = cv2.resize(im, (W // q, H // q), interpolation=cv2.INTER_AREA).astype(np.float32)
    ok = np.ones(small.shape[:2], np.float32)
    ok[y0 // q - 2:y1 // q + 2, x0 // q - 2:x1 // q + 2] = 0
    sig = 18
    num = cv2.GaussianBlur(small * ok[..., None], (0, 0), sig)
    den = cv2.GaussianBlur(ok, (0, 0), sig)[..., None]
    fill = cv2.resize(num / np.maximum(den, 1e-3), (W, H), interpolation=cv2.INTER_CUBIC)
    out = im.copy()
    out[y0:y1, x0:x1] = np.clip(fill[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    return out


def skunk():
    """Dentro la mano di Skunk al raduno, fuori dalla sua mano al parco."""
    T0 = 42.38
    base = leggi(T0, 100)
    out = []
    for i, im in enumerate(base):
        t = T0 + i / FPS
        if 43.14 <= t < 43.38:                        # dentro la mano tesa
            p = ease_in((t - 43.14) / 0.24)
            out.append(vista(senza_scritta(im), 1 + 1.0 * p, ax=0.40, ay=0.42, zblur=1.3 * p))
        elif 43.38 <= t < 43.70:                      # fuori dalla mano, al parco
            p = ease_out((t - 43.38) / 0.32)
            out.append(vista(senza_scritta(im), 2.0 - 1.0 * p, ax=0.42, ay=0.50, zblur=1.3 * (1 - p)))
        else:
            out.append(im)
    scrivi(out, os.path.join(OUT, "skunk_mano.mp4"))


if __name__ == "__main__":
    for w in (sys.argv[3:] or ["clod", "dearwave"]):
        globals()[w]()
