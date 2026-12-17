#!/usr/bin/env python3
"""Versione verticale 9:16 del visual v4 (stesso montaggio): immagine 3:4 al centro,
sopra e sotto fondo nero con il B★ in alto; testo riga per riga sotto l'immagine; scritte bianche.
Poi taglia i pezzi per Reel/TikTok.
uso: python3 verticale_v4.py V4_DIR MASTER.wav BEATS.json RIGHE.json OUT_DIR"""
import sys, subprocess, json, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V4, AUDIO, BEATS, RIGHE, OUT = sys.argv[1:6]
V4, OUT = os.path.abspath(V4), os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True)
FPS, DUR, END, BR = 24, 192.0, 184.5, "/home/user/brokekiddz-studio/brand"
W, H, Y0 = 1080, 1920, 240          # immagine 1080x1440 da y=240 a y=1680
fr = lambda t: round(t * FPS)
beats = json.load(open(BEATS)); P = 0.7435
ext = [beats[0] - k * P for k in range(13, 0, -1)] + beats + [beats[-1] + k * P for k in range(1, 15)]
snap = lambda x: min(ext, key=lambda b: abs(b - x))
CREMA = (243, 239, 230, 255)
def font(nome, size, wght=None):
    f = ImageFont.truetype(f"{BR}/font/{nome}", size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
def centro(d, y, s, f):
    d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=CREMA)

im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
centro(d, 700, "FORSE MI", font("Unbounded-VF.ttf", 120, 800))
centro(d, 840, "ODIERAI", font("Unbounded-VF.ttf", 160, 800))
centro(d, 1060, "DEARWAVE", font("SpaceMono-Bold.ttf", 44))
im.save(f"{OUT}/titolo_v.png")
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
lg = Image.open(f"{BR}/loghi/BK_B-stella_crema.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
lg = lg.resize((int(lg.width * 160 / lg.height), 160)); im.alpha_composite(lg, ((W - lg.width) // 2, 640))
centro(d, 860, "FORSE MI", font("Unbounded-VF.ttf", 96, 800))
centro(d, 970, "ODIERAI", font("Unbounded-VF.ttf", 96, 800))
centro(d, 1120, "DEARWAVE", font("SpaceMono-Bold.ttf", 40))
centro(d, 1190, "FUORI ORA SU TUTTE", font("SpaceMono-Bold.ttf", 34))
centro(d, 1236, "LE PIATTAFORME", font("SpaceMono-Bold.ttf", 34))
im.save(f"{OUT}/chiusura_v.png")
# cornice fissa: B★ e titolo piccolo nella fascia nera in alto
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
lg = Image.open(f"{BR}/loghi/BK_B-stella_crema.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
lg = lg.resize((int(lg.width * 76 / lg.height), 76)); im.alpha_composite(lg, ((W - lg.width) // 2, 62))
centro(d, 168, "DEARWAVE · FORSE MI ODIERAI", font("SpaceMono-Bold.ttf", 28))
im.save(f"{OUT}/cornice_v.png")

# testo: righe a capo entro 860 px (fuori dai tasti a destra), sotto l'immagine
righe = json.load(open(RIGHE)); fs = font("SpaceMono-Bold.ttf", 40)
D = f"{OUT}/righe_v"; os.makedirs(D, exist_ok=True)
vuoto = f"{D}/vuoto.png"; Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(vuoto)
cue = []
for i, r in enumerate(righe):
    if r["s"] is None: continue
    s = r["s"] - 0.1
    nxt = next((x["s"] for x in righe[i + 1:] if x["s"] is not None), DUR)
    e = min(nxt - 0.1, r["e"] + 0.6)
    t = r["t"].replace("’", "'")
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    lines = textwrap.wrap(t, 34)
    om = Image.new("RGBA", im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(om)
    for k, ln in enumerate(lines):
        x, y = (W - dd.textlength(ln, font=fs)) / 2, 1700 + k * 52
        do.text((x + 2, y + 3), ln, font=fs, fill=(0, 0, 0, 230)); dd.text((x, y), ln, font=fs, fill=CREMA)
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
                "-vf", f"fps={FPS},format=argb", "-t", str(DUR), "-c:v", "qtrle", f"{OUT}/righe_v.mov"], check=True)

# inquadratura 3:4 spostata dove il soggetto non è al centro (secondo del vlog -> x del taglio)
SPOSTA = {2068: 100, 2070: 100, 2736: 900, 2737: 900, 2738: 900, 2739: 900}
xe = "555"
for c in json.load(open(f"{V4}/shotlist.json")):
    if c["vlog"] in SPOSTA:
        xe = f"if(between(t,{c['t']:.3f},{c['fine'] - 0.001:.3f}),{SPOSTA[c['vlog']]},{xe})"
fl = "".join(f"drawbox=c=0xF3EFE6@0.85:t=fill:enable='between(t,{x:.3f},{x + 2 / FPS:.3f})',"
             f"drawbox=c=0xF3EFE6@0.35:t=fill:enable='between(t,{x + 2 / FPS:.3f},{x + 3 / FPS:.3f})',"
             for x in (snap(72.05), snap(144.03)))
fc = ("[0:v]split[a][b];"
      f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},drawbox=c=0x0E0E0E:t=fill[bg];"
      f"[b]crop=810:1080:x='{xe}':y=0,scale={W}:1440[fg];[bg][fg]overlay=0:{Y0},"
      "noise=alls=6:allf=t,fade=t=in:st=0:d=2," + fl + f"fade=t=out:st={END - 0.6}:d=0.6[v];"
      "[1:v]format=rgba,fade=t=in:st=2.5:d=1.2:alpha=1,fade=t=out:st=8:d=1:alpha=1[ti];"
      f"[2:v]format=rgba,fade=t=in:st={END + 0.3}:d=0.8:alpha=1[ch];"
      f"[v][5:v]overlay=enable='lt(t,{END})'[v0];[v0][ti]overlay=enable='lt(t,9.1)'[v1];[v1][ch]overlay[v2];[v2][4:v]overlay,format=yuv420p[out]")
full = f"{OUT}/forse_mi_odierai_visual_9x16.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{V4}/seg/lista.txt",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/titolo_v.png",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/chiusura_v.png",
                "-i", AUDIO, "-i", f"{OUT}/righe_v.mov", "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/cornice_v.png", "-filter_complex", fc, "-map", "[out]", "-map", "3:a",
                "-t", str(DUR), "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", full], check=True)

# pezzi per Reel/TikTok: (nome, inizio, fine) presi su inizio riga, tagliati sul beat
PEZZI = [("1_vivo_per_la_musica", 22.8, 38.6), ("2_clod_e_reddo", 40.9, 60.84),
         ("3_ritornello", 70.9, 96.06), ("4_aprilia_giovane_principe", 121.4, 144.03),
         ("5_le_notti_da_solo", 95.02, 117.22)]
for nome, a, b in PEZZI:
    a, b = snap(a) - 0.15, snap(b) - 0.05
    du = b - a
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", full, "-t", f"{du:.3f}",
                    "-vf", "fade=t=in:st=0:d=0.25", "-af", f"afade=t=in:st=0:d=0.15,afade=t=out:st={du - 0.6:.3f}:d=0.6",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-c:a", "aac", "-b:a", "320k",
                    "-movflags", "+faststart", f"{OUT}/odierai_{nome}.mp4"], check=True)
print("ok")
