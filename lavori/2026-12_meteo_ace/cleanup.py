# Remove dark leftovers of other people from Ace's mask (keeps hair near his face and the blanket at the bottom).
# python cleanup.py <scene> <start> <end>
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
n, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for i in range(a, b + 1):
    m = np.asarray(Image.open(f"work/r{n}/{i:04d}.png").convert("L").resize((960, 540))).astype(np.float32)
    rgb = np.asarray(Image.open(f"work/f{n}/{i:04d}.jpg").convert("RGB").resize((960, 540))).astype(np.float32)
    lum = rgb.mean(-1)
    inside = m > 90
    lit = inside & (lum > 110)
    near = ndimage.distance_transform_edt(~lit) <= 55
    rows = np.arange(540)[:, None] < 0.80 * 540
    xx = np.arange(960)[None, :]
    sw = inside & (lum > 150)
    chest_x = np.median(np.nonzero(sw)[1]) if sw.any() else 480
    drop = inside & (lum < 85) & (~near | (xx < chest_x - 60)) & rows
    m[drop] = 0
    lab, k = ndimage.label(m > 90)
    if k > 1:  # keep pieces that hold Ace's bright pixels or touch the bottom edge (blanket)
        keep = np.zeros(k + 1, bool)
        for j in range(1, k + 1):
            r = lab == j
            keep[j] = (r & (lum > 110)).sum() > 800 or r[-3:].any()
        m = np.where(keep[lab], m, 0)
    m = ndimage.grey_closing(m, size=5)
    Image.fromarray(m.clip(0, 255).astype(np.uint8)).resize((1920, 1080), Image.LANCZOS).save(f"work/a{n}/{i:04d}.png")
