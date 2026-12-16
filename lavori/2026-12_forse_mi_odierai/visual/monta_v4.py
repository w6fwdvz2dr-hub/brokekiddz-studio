#!/usr/bin/env python3
"""Visual di «forse mi odierai» v4: clip scelte barra per barra sul testo (piano_v4.py),
tagli sul beat, velocità normale (niente speed ramp, rallenty, stutter), color neutra con grana leggera,
testo piccolo in basso riga per riga, scritte tutte bianche.
uso: python3 monta_v4.py VLOG.mov MASTER.wav BEATS.json RIGHE.json OUT_DIR"""
import sys, subprocess, json, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from piano_v4 import PIANO
VLOG, AUDIO, BEATS, RIGHE, OUT = sys.argv[1:6]
OUT = os.path.abspath(OUT); os.makedirs(f"{OUT}/seg", exist_ok=True)
FPS, DUR, END, BR = 24, 192.0, 184.5, "/home/user/brokekiddz-studio/brand"
P = 0.7435
beats = json.load(open(BEATS))
ext = [beats[0] - k * P for k in range(13, 0, -1)] + beats + [beats[-1] + k * P for k in range(1, 15)]
snap = lambda x: min(ext, key=lambda b: abs(b - x))
fr = lambda t: round(t * FPS)
RIT = [(72.05, 96.06), (144.03, 168.04)]

tagli = []   # (inizio, fine, secondo del vlog, ritornello?)
for n, (a, b, passo, clip) in enumerate(PIANO):
    A = 0.0 if n == 0 else snap(a)
    Bv = END if n == len(PIANO) - 1 else snap(b)
    slot = [x for x in ext if A - 0.05 <= x < Bv - 0.05][::passo] or [A]
    slot[0] = A
    k = min(len(clip), len(slot))
    if k < len(clip): print("attenzione: troppe clip in", a, b, "-> uso", k)
    bordi = [slot[j * len(slot) // k] for j in range(k)] + [Bv]
    for j in range(k):
        t0, t1 = bordi[j], bordi[j + 1]
        tagli.append((t0, t1, clip[j], any(r0 - 0.05 <= t0 < r1 for r0, r1 in RIT)))

def rendi(job):
    i, (t0, t1, src, rit) = job
    o = f"{OUT}/seg/{i:03d}.mp4"
    n = fr(t1) - fr(t0)
    if os.path.exists(o) and os.path.getsize(o) > 0 and not rit: return o   # già fatto
    z = "1.05-0.05*min(t/0.3,1)" if rit else "1"
    vf = (f"fps={FPS},scale=1920:1080,crop=w='iw/({z})':h='ih/({z})':x='(iw-ow)/2':y='(ih-oh)/2',"
          "scale=1920:1080,setsar=1")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(src + 0.2), "-i", VLOG, "-frames:v", str(n), "-an",
                    "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", o], check=True)
    return o
with ThreadPoolExecutor(3) as ex: files = list(ex.map(rendi, enumerate(tagli)))
json.dump([{"t": round(a, 2), "fine": round(b, 2), "vlog": s, "rit": r} for a, b, s, r in tagli],
          open(f"{OUT}/shotlist.json", "w"), indent=0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0E0E0E:s=1920x1080:r={FPS}",
                "-frames:v", str(fr(DUR) - fr(END)), "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p",
                f"{OUT}/seg/zzz.mp4"], check=True)
files.append(f"{OUT}/seg/zzz.mp4")
open(f"{OUT}/seg/lista.txt", "w").write("".join(f"file '{p}'\n" for p in files))

# grafiche, tutte bianche (crema)
CREMA = (243, 239, 230, 255)
def font(nome, size, wght=None):
    f = ImageFont.truetype(f"{BR}/font/{nome}", size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
def centro(d, y, s, f):
    d.text(((1920 - d.textlength(s, font=f)) / 2, y), s, font=f, fill=CREMA)
im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
centro(d, 330, "FORSE MI", font("Unbounded-VF.ttf", 150, 800))
centro(d, 500, "ODIERAI", font("Unbounded-VF.ttf", 230, 800))
centro(d, 790, "DEARWAVE", font("SpaceMono-Bold.ttf", 46))
im.save(f"{OUT}/titolo.png")
im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
lg = Image.open(f"{BR}/loghi/BK_B-stella_crema.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
lg = lg.resize((int(lg.width * 170 / lg.height), 170)); im.alpha_composite(lg, ((1920 - lg.width) // 2, 250))
centro(d, 500, "FORSE MI ODIERAI", font("Unbounded-VF.ttf", 96, 800))
centro(d, 640, "DEARWAVE", font("SpaceMono-Bold.ttf", 40))
centro(d, 720, "FUORI ORA SU TUTTE LE PIATTAFORME", font("SpaceMono-Bold.ttf", 30))
im.save(f"{OUT}/chiusura.png")

# testo in basso, una riga alla volta (testo di dearwave, tempi dalla voce separata)
righe = json.load(open(RIGHE))
fs = font("SpaceMono-Bold.ttf", 38)
D = f"{OUT}/righe"; os.makedirs(D, exist_ok=True)
vuoto = f"{D}/vuoto.png"; Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)).save(vuoto)
cue = []
for i, r in enumerate(righe):
    if r["s"] is None: continue
    s = r["s"] - 0.1
    nxt = next((x["s"] for x in righe[i + 1:] if x["s"] is not None), DUR)
    e = min(nxt - 0.1, r["e"] + 0.6)
    t = r["t"].replace("’", "'")
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    w = dd.textlength(t, font=fs); x, y = (1920 - w) / 2, 968
    om = Image.new("RGBA", im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(om)
    do.text((x + 2, y + 3), t, font=fs, fill=(0, 0, 0, 220))
    dd.text((x, y), t, font=fs, fill=CREMA)
    p = f"{D}/{i:02d}.png"; Image.alpha_composite(om.filter(ImageFilter.GaussianBlur(3)), im).save(p)
    cue.append((s, e, p))
lst, t = [], 0
for a, b, p in cue:
    if fr(a) > t: lst.append((vuoto, fr(a) - t))
    lst.append((p, fr(b) - fr(a))); t = fr(b)
lst.append((vuoto, fr(DUR) - t))
with open(f"{D}/lista.txt", "w") as fh:
    for p, n in lst: fh.write(f"file '{p}'\nduration {n / FPS:.6f}\n")
    fh.write(f"file '{vuoto}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{D}/lista.txt",
                "-vf", f"fps={FPS},format=argb", "-t", str(DUR), "-c:v", "qtrle", f"{OUT}/righe.mov"], check=True)

fl = "".join(f"drawbox=c=0xF3EFE6@0.85:t=fill:enable='between(t,{x:.3f},{x + 2 / FPS:.3f})',"
             f"drawbox=c=0xF3EFE6@0.35:t=fill:enable='between(t,{x + 2 / FPS:.3f},{x + 3 / FPS:.3f})',"
             for x in (snap(72.05), snap(144.03)))
fc = ("[0:v]noise=alls=6:allf=t,fade=t=in:st=0:d=2," + fl + f"fade=t=out:st={END - 0.6}:d=0.6[v];"
      "[1:v]format=rgba,fade=t=in:st=2.5:d=1.2:alpha=1,fade=t=out:st=8:d=1:alpha=1[ti];"
      f"[2:v]format=rgba,fade=t=in:st={END + 0.3}:d=0.8:alpha=1[ch];"
      "[v][ti]overlay=enable='lt(t,9.1)'[v1];[v1][ch]overlay[v2];[v2][4:v]overlay,format=yuv420p[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/seg/lista.txt",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/titolo.png",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/chiusura.png",
                "-i", AUDIO, "-i", f"{OUT}/righe.mov", "-filter_complex", fc, "-map", "[out]", "-map", "3:a",
                "-t", str(DUR), "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", f"{OUT}/forse_mi_odierai_visual.mp4"], check=True)
print("ok", len(tagli), "tagli")
