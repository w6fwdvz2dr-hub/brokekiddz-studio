# "ce l'ho l'ovetto, non è Giochi Preziosi": chocolate egg drops from the top,
# hash block rises from the bottom, both bounce in and float.
# python props.py <start_s> <dur_s> <out.mp4>
import sys, os, subprocess, math
import numpy as np
from PIL import Image
t0, dur, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
FPS, W, H = 50, 1920, 1080
SRC = "input/serate.mov"
fr = "work/ov_f"; dst = "work/ov_c"
os.makedirs(fr, exist_ok=True); os.makedirs(dst, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(dur), "-i", SRC,
                "-vf", "scale=1920:1080", "-q:v", "2", f"{fr}/%04d.jpg"], check=True)

def load(p, size):
    im = Image.open(p).convert("RGBA")
    im = im.crop(im.getbbox())
    s = size / max(im.size)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)

egg = load("output/ovetto.png", 400)
hsh = load("output/panetta.png", 430)

def back_out(x):  # overshoot ease
    x = min(max(x, 0), 1); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# (sprite, enter time, from y, to (x,y) centre, spin)
items = [(egg, 74.40, -350, (560, 430), -8),
         (hsh, 74.62, H + 350, (1360, 640), 6)]
ENTER = 0.38
files = sorted(os.listdir(fr))
for k, f in enumerate(files):
    t = t0 + k / FPS
    im = Image.open(f"{fr}/{f}").convert("RGBA")
    for spr, te, y0, (cx, cy), spin in items:
        if t < te:
            continue
        e = back_out((t - te) / ENTER)
        y = y0 + (cy - y0) * e + 10 * math.sin((t - te) * 4)
        ang = spin * (1 - min((t - te) / ENTER, 1)) + 3 * math.sin((t - te) * 3)
        s = spr.rotate(ang, resample=Image.BICUBIC, expand=True)
        # soft drop shadow
        sh = Image.new("RGBA", s.size, (0, 0, 0, 0))
        a = s.split()[3].point(lambda v: int(v * 0.45))
        sh.putalpha(a)
        im.alpha_composite(sh, (int(cx - s.width / 2 + 14), int(y - s.height / 2 + 18)))
        im.alpha_composite(s, (int(cx - s.width / 2), int(y - s.height / 2)))
    im.convert("RGB").save(f"{dst}/{f}", quality=94)

subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{dst}/%04d.jpg",
                "-ss", str(t0), "-t", str(dur), "-i", SRC, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-shortest", out], check=True)
print(out)
