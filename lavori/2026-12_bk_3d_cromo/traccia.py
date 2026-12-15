"""Ricava i contorni vettoriali del B★ dal PNG ufficiale -> shapes.json (esterni + buchi)."""
import sys, json, cv2, numpy as np
from PIL import Image
im = np.array(Image.open(sys.argv[1]).convert("RGBA"))
a = im[:, :, 3]
m = ((a > 128) & (im[:, :, :3].mean(2) < 128)).astype(np.uint8) * 255
m = cv2.resize(m, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
m = cv2.GaussianBlur(m, (5, 5), 0); _, m = cv2.threshold(m, 127, 255, cv2.THRESH_BINARY)
cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
H, W = m.shape; s = 2.0 / H  # altezza normalizzata = 2
def liscia(c, sigma=2.0, passo=5.0):
    """Leviga il contorno (rumore dei pixel) e lo ricampiona a passo costante; le punte restano."""
    c = c.reshape(-1, 2).astype(float)
    k = np.exp(-0.5 * (np.arange(-8, 9) / sigma) ** 2); k /= k.sum()
    c = np.stack([np.convolve(np.r_[c[-8:, i], c[:, i], c[:8, i]], k, "valid") for i in (0, 1)], 1)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[c, c[:1]], axis=0).T))]
    u = np.arange(0, d[-1], passo)
    cc = np.r_[c, c[:1]]
    return np.stack([np.interp(u, d, cc[:, 0]), np.interp(u, d, cc[:, 1])], 1).astype(np.float32).reshape(-1, 1, 2)
def pts(c):
    c = cv2.approxPolyDP(liscia(c), 0.7, True).reshape(-1, 2)
    return [[round(float(x - W / 2) * s, 5), round(float(H / 2 - y) * s, 5)] for x, y in c]
shapes = []
for i, c in enumerate(cs):
    if hier[0][i][3] != -1 or cv2.contourArea(c) < 200: continue
    holes, j = [], hier[0][i][2]
    while j != -1:
        if cv2.contourArea(cs[j]) > 200: holes.append(pts(cs[j]))
        j = hier[0][j][0]
    shapes.append({"outer": pts(c), "holes": holes})
json.dump({"aspect": W / H, "shapes": shapes}, open(sys.argv[2], "w"))
print(len(shapes), "forme", [len(x["holes"]) for x in shapes], [len(x["outer"]) for x in shapes])
