# Draw a weatherman pointer in Ace's hand, aimed at the red APRILIA pin,
# on top of the Higgsfield-edited shot.
# python stick.py <frames_dir> <masks_dir> <src_video> <out.mp4> <pin_x> <pin_y> <mode upleft|right>
import sys, os, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

fr, ms, src, outp = sys.argv[1:5]
pin = np.array([float(sys.argv[5]), float(sys.argv[6])])
mode = sys.argv[7]
tmp = fr.rstrip("/") + "_stick"; os.makedirs(tmp, exist_ok=True)

def find_pin(rgb, person, last):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    red = (r > 170) & (g < 90) & (b < 90) & ~person
    lab, k = ndimage.label(red)
    best, bd = None, 1e9
    for j in range(1, k + 1):
        ys, xs = np.nonzero(lab == j)
        if not (60 < len(xs) < 6000):
            continue
        c = np.array([xs.mean(), ys.min() + 0.75 * (ys.max() - ys.min())])  # pin tip
        d = np.linalg.norm(c - last)
        if d < bd and d < 260:
            best, bd = c, d
    return best

def find_hand(m):
    ys, xs = np.nonzero(m[::4, ::4] > 120)
    if not len(xs):
        return None
    xs, ys = xs * 4, ys * 4
    if mode == "right":
        sel = xs >= np.percentile(xs, 99.5)
    else:
        sc = xs + ys
        sel = sc <= np.percentile(sc, 0.4)
    return np.array([xs[sel].mean(), ys[sel].mean()])

hand = None
files = sorted(glob.glob(fr + "/*.jpg"))
for f in files:
    n = os.path.basename(f)[:-4]
    im = Image.open(f).convert("RGBA")
    rgb = np.asarray(im.convert("RGB")).astype(int)
    m = np.asarray(Image.open(f"{ms}/{n}.png").convert("L"))
    person = ndimage.binary_dilation(m > 100, iterations=10)
    p = find_pin(rgb, person, pin)
    if p is not None:
        pin = 0.5 * pin + 0.5 * p
    hp = find_hand(m)
    if hp is not None:
        hand = hp if hand is None or np.linalg.norm(hp - hand) > 200 else 0.55 * hand + 0.45 * hp
    if hand is not None:
        d = pin - hand; dist = np.linalg.norm(d)
        if dist > 40:
            u = d / dist
            a = hand - u * 30
            b = hand + u * min(dist - 6, 520)
            ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            dr.line([tuple(a + [4, 5]), tuple(b + [4, 5])], fill=(0, 0, 0, 80), width=11)
            dr.line([tuple(a), tuple(b)], fill=(20, 20, 22, 255), width=9)
            dr.line([tuple(a - [0, 2]), tuple(b - [0, 2])], fill=(110, 110, 115, 210), width=2)
            dr.ellipse([b[0] - 6, b[1] - 6, b[0] + 6, b[1] + 6], fill=(225, 225, 220, 255))
            # the hand stays in front of the stick's back end
            ov = ov.filter(ImageFilter.GaussianBlur(0.8))
            hand_mask = Image.new("L", im.size, 0)
            ImageDraw.Draw(hand_mask).ellipse([hand[0] - 34, hand[1] - 34, hand[0] + 34, hand[1] + 34], fill=255)
            hm = np.asarray(hand_mask) & (m > 120)
            ova = np.asarray(ov).copy()
            ova[..., 3] = np.where(hm, (ova[..., 3] * 0.15).astype(np.uint8), ova[..., 3])
            im = Image.alpha_composite(im, Image.fromarray(ova))
    im.convert("RGB").save(f"{tmp}/{n}.jpg", quality=94)

fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                      "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", fps, "-i", f"{tmp}/%04d.jpg", "-i", src,
                "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-shortest", outp], check=True)
print(outp)
