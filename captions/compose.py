import os, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS = 30000/1001
FR = sorted(glob.glob("work/frames/*.png")); N = len(FR)
MD = "work/masks_u2net_human_seg"
W, H = Image.open(FR[0]).size
BIG, BIG_T = "QUALCOSA", 2.5
CAPS = [(0.3, "broke kiddz"), (1.4, "sta costruendo"), (5.0, "a breve.")]
fb = BIG_T and round(BIG_T*FPS)+1

def mask(i):  # light temporal smoothing against flicker
    ms = [np.asarray(Image.open(f"{MD}/{j:04d}.png").convert("L"), np.float32)
          for j in (i-1, i, i+1) if os.path.exists(f"{MD}/{j:04d}.png")]
    return Image.fromarray(np.mean(ms, 0).astype(np.uint8))

# big word size: ~85% of width
fs = 10
while ImageFont.truetype("fonts/Anton.ttf", fs+2).getbbox(BIG)[2] <= 0.85*W: fs += 2
font = ImageFont.truetype("fonts/Anton.ttf", fs); l,t,r,b = font.getbbox(BIG)
bw, bh = r-l, b-t
# top of head from the mask on the word frame, middle 60% of width
m = np.asarray(mask(fb)) > 128
cols = m[:, int(W*.2):int(W*.8)]
head = np.argmax(cols.any(1))
def coverage(y):
    img = Image.new("L", (W,H)); ImageDraw.Draw(img).text(((W-bw)/2-l, y-t), BIG, font=font, fill=255)
    a = np.asarray(img) > 128
    return (a & m).sum()/max(a.sum(),1)
wy = head - 0.4*bh
while coverage(wy) < .15 and wy+bh < H*.8: wy += 10
print("font", fs, "head", head, "word_top", int(wy), "cover", round(coverage(wy),2))

cfont = ImageFont.truetype("fonts/Inter-Bold.ttf", int(W*.07))
cap_y = max(H*.15, min(wy - 1.6*int(W*.07), H*.65))

def big_layer(i):
    k = i - fb
    if k < 0: return None
    s = [0.8, 0.9, 0.98, 1.05, 1.03, 1.0][k] if k < 6 else 1.0
    s = min(s, W/bw*0.98)
    img = Image.new("RGBA", (W,H))
    f2 = ImageFont.truetype("fonts/Anton.ttf", int(fs*s)); l2,t2,r2,b2 = f2.getbbox(BIG)
    cx, cy = W/2, wy + bh/2
    ImageDraw.Draw(img).text((cx-(r2-l2)/2-l2, cy-(b2-t2)/2-t2), BIG, font=f2, fill="white")
    return img

def caps_layer(t):
    cur = [c for c in CAPS if c[0] <= t]
    if not cur: return None
    txt = cur[-1][1]
    img = Image.new("RGBA", (W,H)); d = ImageDraw.Draw(img)
    l,tt,r,b = cfont.getbbox(txt); x = (W-(r-l))/2-l
    sh = Image.new("RGBA", (W,H)); ImageDraw.Draw(sh).text((x, cap_y-tt+6), txt, font=cfont, fill=(0,0,0,170))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(img).text((x, cap_y-tt), txt, font=cfont, fill="white")
    return img

os.makedirs("work/out", exist_ok=True)
for i in range(1, N+1):
    t = (i-1)/FPS
    fr = Image.open(FR[i-1]).convert("RGBA")
    big = big_layer(i)
    if big is not None:
        fr = Image.alpha_composite(fr, big)
        person = Image.open(FR[i-1]).convert("RGBA"); person.putalpha(mask(i))
        fr = Image.alpha_composite(fr, person)
    c = caps_layer(t)
    if c is not None: fr = Image.alpha_composite(fr, c)
    fr.convert("RGB").save(f"work/out/{i:04d}.png")
print("frames", N)
