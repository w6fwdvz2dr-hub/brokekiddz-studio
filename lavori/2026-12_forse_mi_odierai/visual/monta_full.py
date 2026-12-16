#!/usr/bin/env python3
"""Visual di «forse mi odierai», pezzo intero: clip del vlog tagliate sul beat.
uso: python3 monta_full.py VLOG.mov MASTER.wav BEATS.json OUT_DIR"""
import sys, subprocess, json, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
VLOG, AUDIO, BEATS, OUT = sys.argv[1:5]
os.makedirs(f"{OUT}/seg", exist_ok=True)
FPS, DUR, BR = 24, 192.0, "/home/user/brokekiddz-studio/brand"
beats = json.load(open(BEATS))
# sezioni del pezzo (secondi) e ogni quante battute si taglia
SEZ = [("intro", 0, 24, 4), ("strofa1", 24, 68, 2), ("pausa1", 68, 72, 99), ("rit1", 72, 96, 1),
       ("pausa2", 96, 104, 99), ("strofa2", 104, 140, 2), ("pausa3", 140, 144, 99), ("rit2", 144, 168, 1),
       ("outro", 168, 184.5, 4)]
END = 184.5   # da qui chiusura su nero
# secondi del vlog, scelti a mano dai fogli di anteprima (niente sigarette, niente scritte del vlog)
POOL = {
 "intro":   [2700, 1524, 572, 2620, 2676, 1236],
 "strofa1": [44, 52, 68, 92, 108, 124, 132, 148, 156, 180, 188, 316, 324, 396, 420, 428, 436, 444, 452, 460,
             468, 476, 484, 516, 524, 532, 556, 564, 628, 660, 676, 684, 708, 716, 764, 780, 796, 804, 828, 868],
 "pausa1":  [2708],
 "rit1":    [1604, 1620, 1772, 1660, 1580, 1764, 1612, 1668, 1588, 1732, 1628, 1740, 1596, 1676, 1636, 1748,
             1644, 1780, 1652, 1788, 1708, 1796, 1724, 1804, 1252, 1260, 1244, 2684, 1836, 1860, 2708, 1900],
 "pausa2":  [3012],
 "strofa2": [2012, 2020, 2044, 2052, 2060, 2092, 2100, 2124, 2132, 2140, 2156, 2164, 2204, 2220, 2996, 2236,
             2244, 2548, 2556, 2564, 2644, 2652, 2660, 2668, 2692, 2700, 2716, 2724, 2732, 2740, 2748, 2764,
             2772, 2820, 2828, 2844, 2860, 2892, 2948, 2956, 2964, 2972, 2996, 3044, 3052, 3060, 1140, 1148],
 "pausa3":  [836],
 "rit2":    [1606, 1623, 1775, 1663, 1583, 1767, 1615, 1671, 1591, 1735, 1631, 1743, 1599, 1679, 1639, 1751,
             1647, 1783, 1655, 1791, 1711, 1799, 1727, 1807, 1255, 1263, 2687, 1839, 1863, 2711, 2644, 2660],
 "outro":   [3020, 2676, 1516, 3084, 2620],
}
fr = lambda t: round(t * FPS)
cuts = []   # (inizio, sezione)
for nome, a, b, ogni in SEZ:
    bs = [x for x in beats if a - 0.2 <= x < b - 0.2]
    if nome == "intro":
        punti = [0.0] + [x for x in bs[::ogni] if x > 2]
    elif ogni == 99 or not bs:
        punti = [a]
    else:
        punti = [bs[0] if abs(bs[0] - a) < 0.5 else a] + bs[ogni::ogni]
    if cuts and abs(punti[0] - cuts[-1][0]) < 0.3: punti = punti[1:]
    cuts += [(p, nome) for p in punti]
cuts = [(max(0.0, c), n) for c, n in cuts]
usati = {k: 0 for k in POOL}
jobs = []
for i, (t0, nome) in enumerate(cuts):
    t1 = cuts[i + 1][0] if i + 1 < len(cuts) else END
    n = fr(t1) - fr(t0)
    if n <= 0: continue
    p = POOL[nome]; src = p[usati[nome] % len(p)]; usati[nome] += 1
    lento = nome in ("intro", "outro", "pausa1", "pausa2", "pausa3")
    z0, tz = (1.06, max(1.5, n / FPS)) if lento else ((1.10, 0.25) if nome.startswith("rit") else (1.05, 0.5))
    dz = f"{z0}-{z0-1:.2f}*min(t/{tz:.2f},1)"
    vf = (f"fps={FPS},scale=1920:1080,crop=w='iw/({dz})':h='ih/({dz})':x='(iw-ow)/2':y='(ih-oh)/2',"
          "scale=1920:1080,setsar=1")
    jobs.append((i, src, n, vf, nome, t0))
def rendi(j):
    i, src, n, vf, nome, t0 = j
    o = f"{OUT}/seg/{i:03d}.mp4"
    if os.path.exists(o): return o
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(src), "-i", VLOG, "-frames:v", str(n), "-an",
                    "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", o], check=True)
    return o
with ThreadPoolExecutor(3) as ex: files = list(ex.map(rendi, jobs))
json.dump([{"i": j[0], "src": j[1], "frames": j[2], "sez": j[4], "t": round(j[5], 2)} for j in jobs],
          open(f"{OUT}/shotlist.json", "w"), indent=0)
n = fr(DUR) - fr(END)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0E0E0E:s=1920x1080:r={FPS}",
                "-frames:v", str(n), "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", f"{OUT}/seg/zzz.mp4"], check=True)
files.append(f"{OUT}/seg/zzz.mp4")
open(f"{OUT}/seg/lista.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in files))

CREMA, GIALLO = (243, 239, 230, 255), (233, 245, 27, 255)
def font(nome, size, wght=None):
    f = ImageFont.truetype(f"{BR}/font/{nome}", size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
def centro(d, y, s, f, col):
    d.text(((1920 - d.textlength(s, font=f)) / 2, y), s, font=f, fill=col)
im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
centro(d, 330, "FORSE MI", font("Unbounded-VF.ttf", 150, 800), CREMA)
centro(d, 500, "ODIERAI", font("Unbounded-VF.ttf", 230, 800), GIALLO)
centro(d, 790, "DEARWAVE", font("SpaceMono-Bold.ttf", 46), CREMA)
im.save(f"{OUT}/titolo.png")
im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
lg = Image.open(f"{BR}/loghi/BK_B-stella_crema.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
lg = lg.resize((int(lg.width * 170 / lg.height), 170)); im.alpha_composite(lg, ((1920 - lg.width) // 2, 250))
centro(d, 500, "FORSE MI ODIERAI", font("Unbounded-VF.ttf", 96, 800), CREMA)
centro(d, 640, "DEARWAVE", font("SpaceMono-Bold.ttf", 40), GIALLO)
centro(d, 720, "FUORI ORA SU TUTTE LE PIATTAFORME", font("SpaceMono-Bold.ttf", 30), CREMA)
im.save(f"{OUT}/chiusura.png")

# flash crema all'attacco dei ritornelli
fl = "".join(f"drawbox=c=0xF3EFE6@0.85:t=fill:enable='between(t,{x},{x+2/FPS})',"
             f"drawbox=c=0xF3EFE6@0.35:t=fill:enable='between(t,{x+2/FPS},{x+4/FPS})'," for x in
             [c for c, nm in cuts if nm.startswith("rit")][:1] + [c for c, nm in cuts if nm == "rit2"][:1])
fc = ("[0:v]eq=contrast=1.10:saturation=0.82:gamma=0.96,colorbalance=rs=0.04:bs=-0.03:rh=0.03:bh=-0.04,"
      "noise=alls=14:allf=t,vignette=PI/5,fade=t=in:st=0:d=2," + fl +
      f"fade=t=out:st={END-0.6}:d=0.6[v];"
      "[1:v]format=rgba,fade=t=in:st=2.5:d=1.2:alpha=1,fade=t=out:st=9:d=1.2:alpha=1[ti];"
      f"[2:v]format=rgba,fade=t=in:st={END+0.3}:d=0.8:alpha=1[ch];"
      "[v][ti]overlay=enable='lt(t,10.3)'[v1];[v1][ch]overlay,format=yuv420p[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/seg/lista.txt",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/titolo.png",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/chiusura.png",
                "-i", AUDIO, "-filter_complex", fc, "-map", "[out]", "-map", "3:a",
                "-t", str(DUR), "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", f"{OUT}/forse_mi_odierai_visual.mp4"], check=True)
print("ok", len(jobs), "tagli")
