#!/usr/bin/env python3
"""Visual di «forse mi odierai», pezzo intero: clip del vlog tagliate sul beat.
Parole giganti del testo a tempo (parole_giganti.py).
Effetti: speed ramp prima dei ritornelli, rallenty nelle pause, stutter e doppi tagli
nei ritornelli, flash e scossone sui colpi. Color neutra, solo grana leggera.
uso: python3 monta_full.py VLOG.mov MASTER.wav BEATS.json OUT_DIR"""
import sys, subprocess, json, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
VLOG, AUDIO, BEATS, OUT = sys.argv[1:5]
os.makedirs(f"{OUT}/seg", exist_ok=True)
FPS, DUR, BR = 24, 192.0, "/home/user/brokekiddz-studio/brand"
beats = json.load(open(BEATS))
B = lambda a, b: [x for x in beats if a - 0.1 <= x < b - 0.1]

# secondi del vlog, scelti a mano dai fogli di anteprima
POOL = {
 "intro":   [2700, 1524, 572, 2620, 2676, 1236, 1516, 2644, 92, 100],
 "strofa1": [44, 52, 68, 92, 108, 124, 132, 148, 156, 180, 188, 316, 324, 396, 420, 428, 436, 444, 452, 460,
             468, 476, 484, 516, 524, 532, 556, 564, 628, 660, 676, 684, 708, 716, 764, 780, 796, 804, 828, 868],
 "rit1":    [1604, 1620, 1772, 1660, 1580, 1764, 1612, 1668, 1588, 1732, 1628, 1740, 1596, 1676, 1636, 1748,
             1644, 1780, 1652, 1788, 1708, 1796, 1724, 1804, 1252, 1260, 1244, 2684, 1836, 1860, 2708, 1900,
             1606, 1623, 1775, 1663, 1583, 1767, 1615, 1671],
 "strofa2": [2012, 2020, 2044, 2052, 2060, 2092, 2100, 2124, 2132, 2140, 2156, 2164, 2204, 2220, 2996, 2236,
             2244, 2548, 2556, 2564, 2644, 2652, 2660, 2668, 2692, 2700, 2716, 2724, 2732, 2740, 2748, 2764,
             2772, 2820, 2828, 2844, 2860, 2892, 2948, 2956, 2964, 2972, 2996, 3044, 3052, 3060, 1140, 1148],
 "rit2":    [1606, 1623, 1775, 1663, 1583, 1767, 1615, 1671, 1591, 1735, 1631, 1743, 1599, 1679, 1639, 1751,
             1647, 1783, 1655, 1791, 1711, 1799, 1727, 1807, 1255, 1263, 2687, 1839, 1863, 2711, 2644, 2660,
             1610, 1626, 1778, 1666, 1586, 1770, 1618, 1674],
 "outro":   [3020, 2676, 1516, 3084, 2620, 2700, 1524, 572, 2964, 3012, 2716, 2740],
 "lento":   [3012, 2964, 1772, 1604, 2708, 836],
}
# piano dei tagli: (inizio, fine, sezione, effetto)
# effetti: "" normale, "slow" rallenty 0.5x, "ramp" da 0.4x a 2.2x verso il colpo, "stut" stutter
piano = []
def aggiungi(punti, fine, sez, eff=lambda k: ""):
    for k, t in enumerate(punti):
        t1 = punti[k + 1] if k + 1 < len(punti) else fine
        piano.append([t, t1, sez, eff(k)])
# intro: due inquadrature al rallenty prima che entri il beat, poi ogni 2 battute
aggiungi([0.0, 4.5], 9.03, "intro", lambda k: "slow")
aggiungi(B(9, 24)[::2], 24.0, "intro")
aggiungi(B(24, 68.2)[::2], 68.29, "strofa1")
piano.append([68.29, 72.05, "lento", "ramp"])                       # rampa verso il ritornello
def ritornello(a, b, sez):
    for k, t in enumerate(B(a, b)):
        nxt = [x for x in beats if x > t + 0.1]
        t1 = min(nxt[0], b) if nxt else b
        if k % 8 == 7:                                               # doppio taglio a fine frase
            m = (t + t1) / 2
            piano.append([t, m, sez, ""]); piano.append([m, t1, sez, ""])
        else:
            piano.append([t, t1, sez, "stut" if k % 4 == 3 else ""])
ritornello(72.05, 96.06, "rit1")
piano.append([96.06, 100.54, "lento", "slow"])
piano.append([100.54, 104.28, "lento", "slow"])
aggiungi(B(104.2, 140.2)[::2], 140.29, "strofa2")
piano.append([140.29, 144.03, "lento", "ramp"])
ritornello(144.03, 168.04, "rit2")
END = 184.5
aggiungi(B(168, 184)[::2], END, "outro", lambda k: "slow" if k % 2 == 0 else "")

fr = lambda t: round(t * FPS)
usati = {k: 0 for k in POOL}
jobs = []
for i, (t0, t1, sez, eff) in enumerate(piano):
    n = fr(t1) - fr(t0)
    if n <= 0: continue
    p = POOL[sez]; src = p[usati[sez] % len(p)]; usati[sez] += 1
    rit = sez.startswith("rit")
    D = n / FPS
    if eff == "slow":
        tempo = "setpts=2.0*PTS,"; z0, tz = 1.06, D
    elif eff == "ramp":
        v0, v1 = 0.4, 2.2; a = (v1 - v0) / D
        tempo = f"setpts='(-{v0}+sqrt({v0}*{v0}+2*{a:.4f}*T))/{a:.4f}/TB',"; z0, tz = 1.0, 1
    else:
        tempo = ""; z0, tz = (1.10, 0.25) if rit else (1.04, 0.6)
    dz = f"{z0}-{z0-1:.2f}*min(t/{tz:.2f},1)" if z0 > 1 else "1"
    # scossone di camera all'attacco nei ritornelli
    sx = "+22*sin(t*70)*exp(-t*9)" if rit else ""
    sy = "+14*cos(t*55)*exp(-t*9)" if rit else ""
    zz = f"max({dz},1.05)" if rit else dz
    vf = (f"{tempo}fps={FPS},scale=1920:1080,crop=w='iw/({zz})':h='ih/({zz})':"
          f"x='(iw-ow)/2{sx}':y='(ih-oh)/2{sy}',scale=1920:1080,setsar=1")
    if eff == "stut":
        vf += ",loop=loop=2:size=3:start=0"
    jobs.append((i, src, n, vf, sez, t0, eff))

def rendi(j):
    i, src, n, vf, sez, t0, eff = j
    o = f"{OUT}/seg/{i:03d}.mp4"
    if os.path.exists(o) and os.path.getsize(o) > 0: return o   # già fatto: riusa
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(src), "-i", VLOG, "-frames:v", str(n), "-an",
                    "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", o], check=True)
    return o
with ThreadPoolExecutor(3) as ex: files = list(ex.map(rendi, jobs))
json.dump([{"i": j[0], "src": j[1], "frames": j[2], "sez": j[4], "t": round(j[5], 2), "eff": j[6]} for j in jobs],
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

# flash: pieno all'attacco dei ritornelli, leggero ogni 2 battute dentro i ritornelli
def flash(x, a1, a2):
    return (f"drawbox=c=0xF3EFE6@{a1}:t=fill:enable='between(t,{x:.3f},{x+2/FPS:.3f})',"
            f"drawbox=c=0xF3EFE6@{a2}:t=fill:enable='between(t,{x+2/FPS:.3f},{x+3/FPS:.3f})',")
fl = ""
for a, b in ((72.05, 96.06), (144.03, 168.04)):
    for k, x in enumerate(B(a, b)):
        fl += flash(x, 0.9, 0.4) if k == 0 else (flash(x, 0.45, 0.15) if k % 2 == 0 else "")
fc = ("[0:v]noise=alls=6:allf=t,fade=t=in:st=0:d=2," + fl +
      f"fade=t=out:st={END-0.6}:d=0.6[v];"
      "[1:v]format=rgba,fade=t=in:st=2.5:d=1.2:alpha=1,fade=t=out:st=8:d=1:alpha=1[ti];"
      f"[2:v]format=rgba,fade=t=in:st={END+0.3}:d=0.8:alpha=1[ch];"
      "[v][ti]overlay=enable='lt(t,9.1)'[v1];[v1][ch]overlay[v2];[v2][4:v]overlay,format=yuv420p[out]")
# parole giganti del testo (parole_giganti.py): traccia trasparente sopra il montaggio
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "parole_giganti.py"), OUT], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/seg/lista.txt",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/titolo.png",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/chiusura.png",
                "-i", AUDIO, "-i", f"{OUT}/parole.mov", "-filter_complex", fc, "-map", "[out]", "-map", "3:a",
                "-t", str(DUR), "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", f"{OUT}/forse_mi_odierai_visual.mp4"], check=True)
print("ok", len(jobs), "tagli")
