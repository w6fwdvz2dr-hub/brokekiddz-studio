#!/usr/bin/env python3
"""Visual di «forse mi odierai»: clip del vlog tagliate sul beat.
uso: python3 monta.py VLOG.mov AUDIO.wav OUT_DIR"""
import sys, subprocess, json, os
from PIL import Image, ImageDraw, ImageFont
VLOG, AUDIO, OUT = sys.argv[1:4]
os.makedirs(f"{OUT}/seg", exist_ok=True)
FPS = 24
BR = "/home/user/brokekiddz-studio/brand"
# (inizio taglio nel brano, secondo di partenza nel vlog)
SHOTS = [
 (0.00, 2620), (2.18, 572), (3.53, 1524), (4.99, 1244), (6.52, 140),          # intro lenta, ogni 2 battute
 (8.08, 1604), (8.94, 1620), (9.71, 1772), (10.45, 1660), (11.19, 484),       # da qui una battuta a taglio
 (11.94, 428), (12.70, 2660), (13.44, 2644), (14.19, 2724), (14.95, 2964),
 (15.70, 3012), (16.46, 2764), (17.21, 836), (17.95, 1732), (18.69, 1764),
 (19.46, 1668), (20.20, 1252), (20.94, 180), (21.71, 2708), (22.45, 1740),
]
END = 23.20       # da qui chiusura su nero
DUR = 25.94
fr = lambda t: round(t * FPS)
lista = []
for i, (t0, src) in enumerate(SHOTS):
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END
    n = fr(t1) - fr(t0)
    lento = t0 < 8.0
    # spinta di zoom all'attacco del taglio (più forte dopo il drop)
    z0 = 1.04 if lento else 1.10
    dz = f"{z0}-{z0-1}*min(t/{0.9 if lento else 0.25},1)"
    vf = (f"fps={FPS},scale=1920:1080,crop=w='iw/({dz})':h='ih/({dz})':x='(iw-ow)/2':y='(ih-oh)/2',"
          f"scale=1920:1080,setsar=1")
    o = f"{OUT}/seg/{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(src), "-i", VLOG, "-frames:v", str(n), "-an",
                    "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", o], check=True)
    lista.append(o)
# chiusura nera
n = fr(DUR) - fr(END)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0E0E0E:s=1920x1080:r={FPS}",
                "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", f"{OUT}/seg/zz.mp4"], check=True)
lista.append(f"{OUT}/seg/zz.mp4")
open(f"{OUT}/seg/lista.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in lista))

# grafiche
CREMA, GIALLO = (243, 239, 230, 255), (233, 245, 27, 255)
def font(nome, size, wght=None):
    f = ImageFont.truetype(f"{BR}/font/{nome}", size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
def testo_centro(d, y, s, f, col):
    w = d.textlength(s, font=f); d.text(((1920 - w) / 2, y), s, font=f, fill=col)
# titolo d'apertura
im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
testo_centro(d, 330, "FORSE MI", font("Unbounded-VF.ttf", 150, 800), CREMA)
testo_centro(d, 500, "ODIERAI", font("Unbounded-VF.ttf", 230, 800), GIALLO)
testo_centro(d, 790, "DEARWAVE", font("SpaceMono-Bold.ttf", 46), CREMA)
im.save(f"{OUT}/titolo.png")
# chiusura
im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
lg = Image.open(f"{BR}/loghi/BK_B-stella_crema.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
lg = lg.resize((int(lg.width * 170 / lg.height), 170)); im.alpha_composite(lg, ((1920 - lg.width) // 2, 250))
testo_centro(d, 500, "FORSE MI ODIERAI", font("Unbounded-VF.ttf", 96, 800), CREMA)
testo_centro(d, 640, "DEARWAVE", font("SpaceMono-Bold.ttf", 40), GIALLO)
testo_centro(d, 720, "FUORI ORA SU TUTTE LE PIATTAFORME", font("SpaceMono-Bold.ttf", 30), CREMA)
im.save(f"{OUT}/chiusura.png")

# assemblaggio: grade, grana, flash sul drop, titolo e chiusura in dissolvenza
D = 8.08
fc = (
 "[0:v]eq=contrast=1.10:saturation=0.82:gamma=0.96,colorbalance=rs=0.04:bs=-0.03:rh=0.03:bh=-0.04,"
 "noise=alls=14:allf=t,vignette=PI/5,"
 f"fade=t=in:st=0:d=0.6,"
 # flash crema di 2 fotogrammi sul drop
 f"drawbox=c=0xF3EFE6@0.85:t=fill:enable='between(t,{D},{D+2/FPS})',"
 f"drawbox=c=0xF3EFE6@0.35:t=fill:enable='between(t,{D+2/FPS},{D+4/FPS})'[v];"
 "[1:v]format=rgba,fade=t=in:st=0.5:d=0.6:alpha=1,fade=t=out:st=1.75:d=0.35:alpha=1[ti];"
 f"[2:v]format=rgba,fade=t=in:st={END+0.15}:d=0.5:alpha=1[ch];"
 "[v][ti]overlay=enable='lt(t,2.18)'[v1];[v1][ch]overlay,format=yuv420p[out]"
)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/seg/lista.txt",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/titolo.png",
                "-loop", "1", "-t", str(DUR), "-i", f"{OUT}/chiusura.png",
                "-i", AUDIO, "-filter_complex", fc, "-map", "[out]", "-map", "3:a",
                "-t", str(DUR), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{OUT}/forse_mi_odierai_visual_prova.mp4"], check=True)
print("ok")
