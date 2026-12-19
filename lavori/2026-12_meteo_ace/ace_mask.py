# Final mask of Ace (+ blanket in scene 1), dropping everyone else.
# python ace_mask.py <scene> <start> <end> <seed_x> <seed_y>   (seed in 960x540 coords)
import os, sys
os.environ["U2NET_HOME"] = "/home/user/brokekiddz-studio/captions/models/rembg"
import numpy as np
from PIL import Image
from scipy import ndimage
n, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
seed = np.array([float(sys.argv[4]), float(sys.argv[5])])
use_sam = n == "1"
if use_sam:
    from rembg import new_session, remove
    sam = new_session("sam")
out = f"work/r{n}"; os.makedirs(out, exist_ok=True)
for i in range(a, b + 1):
    hs = np.asarray(Image.open(f"work/m{n}/{i:04d}.png").convert("L").resize((960, 540)))
    rgb = np.asarray(Image.open(f"work/f{n}/{i:04d}.jpg").convert("RGB").resize((960, 540))).astype(int)
    white = (rgb.min(-1) > 150)  # cream sweater: bright in every channel
    lab, k = ndimage.label(hs > 90)
    others = []
    if k:
        score = ndimage.sum(white, lab, range(1, k + 1))
        best = 1 + int(np.argmax(score))
        ace = np.where(lab == best, hs, 0)
        for j in range(1, k + 1):
            if j != best and (lab == j).sum() > 3000:
                yy, xx = np.nonzero(lab == j)
                others.append([int(xx.mean()), int(yy.mean())])
    else:
        ace = hs
    lum = rgb.mean(-1)
    ys, xs = np.nonzero((ace > 90) & white)
    if len(xs) > 200:
        seed = np.array([np.median(xs), np.median(ys)])
    m = ace.astype(np.float32)
    if use_sam:
        im = Image.open(f"work/f{n}/{i:04d}.jpg").resize((960, 540))
        cx, cy = int(seed[0]), int(min(seed[1], 500))
        bx = int(np.clip(cx - 330, 60, 500))
        sm = remove(im, session=sam, only_mask=True, sam_prompt=[
            {"type": "point", "data": [cx, cy], "label": 1},
            {"type": "point", "data": [bx, 515], "label": 1}] +
            [{"type": "point", "data": o, "label": 0} for o in others])
        sm = np.asarray(sm.convert("L")).astype(np.float32)
        os.makedirs(f"work/s{n}", exist_ok=True)
        Image.fromarray(sm.astype(np.uint8)).save(f"work/s{n}/{i:04d}.png")
        # keep only SAM parts touching the bottom half (sweater + blanket), drop specks
        sl, sk = ndimage.label(sm > 128)
        if sk:
            sizes = ndimage.sum(np.ones_like(sm), sl, range(1, sk + 1))
            keep = np.isin(sl, 1 + np.nonzero(sizes > 1500)[0])
            sm = np.where(keep, sm, 0)
        for j in range(1, k + 1):  # never keep other people
            if (lab == j).sum() > 3000 and not np.any((lab == j) & (ace > 90)):
                sm = np.where((lab == j) & (lum < 80), 0, sm)
        m = np.maximum(m, sm)
    Image.fromarray(m.clip(0, 255).astype(np.uint8)).resize((1920, 1080), Image.LANCZOS).save(f"{out}/{i:04d}.png")
    print(i, flush=True)
