"""Piramide come le locandine (Natale al Sud): file con la stessa grandezza di faccia,
più piccole salendo. Ogni ritaglio è scalato sulla TESTA (cima capelli → mento), non
sull'altezza del ritaglio. Poi ognuno viene spostato il minimo che serve perché il bordo
tagliato del ritaglio finisca dietro chi sta davanti o sotto il taglio."""
import numpy as np, json
from PIL import Image
import os
YT = os.environ.get("YT") == "1"
D = "sorgenti/"; K = 4
W, H, TAGLIO = (3840, 2160, 1377) if YT else (3000, 3000, 1929)
sw, sh = W // K, H // K
# testa: mento come frazione dell'altezza del ritaglio; faccia: centro x come frazione della larghezza
T = {"ace_vlog": (0.41, 0.61), "dear_vlog": (0.58, 0.42), "bayern_pulito": (0.49, 0.56),
     "bimba": (0.43, 0.40), "skunk": (0.37, 0.52), "reddo": (0.31, 0.67), "ea7": (0.51, 0.43),
     "clod2": (0.69, 0.46), "sara2": (0.66, 0.54), "barba": (0.47, 0.46), "ragazzo435": (0.63, 0.58),
     "canotta": (0.50, 0.50), "canotta2": (0.26, 0.17), "senza": (0.55, 0.69), "tee": (0.26, 0.58),
     "cappello": (0.44, 0.47)}
# (nome, testa in px, x faccia, y cima testa) — dal davanti al fondo
P = [("ace_vlog", 650, 800, 700), ("dear_vlog", 650, 2200, 780), ("bayern_pulito", 600, 1500, 640),
     ("bimba", 380, 220, 1060), ("sara2", 420, 2720, 1100),
     ("clod2", 390, 2420, 560), ("skunk", 390, 2800, 520), ("ea7", 360, 560, 380), ("barba", 380, 1130, 380),
     ("reddo", 380, 230, 560), ("canotta", 380, 1960, 360),
     ("tee", 310, 1500, 90), ("senza", 310, 2160, 140),
     ("canotta2", 310, 380, 260), ("cappello", 310, 2600, 220)]
if YT:   # 16:9: stessa piramide, più larga e più bassa
    P = [("ace_vlog", 480, 1380, 520), ("dear_vlog", 480, 2460, 580), ("bayern_pulito", 450, 1920, 470),
         ("bimba", 330, 760, 800), ("sara2", 330, 3160, 780), ("clod2", 300, 3580, 660),
         ("skunk", 300, 2860, 360), ("ea7", 290, 960, 330), ("barba", 290, 1640, 250),
         ("reddo", 290, 420, 560), ("canotta", 290, 2220, 240),
         ("tee", 240, 1920, 40), ("senza", 240, 2520, 90), ("canotta2", 240, 1250, 110),
         ("cappello", 240, 3350, 260), ("berretto", 240, 3700, 200)]
    T["berretto"] = (0.55, 0.47)
FRONTE = {"ace_vlog", "dear_vlog", "bayern_pulito"}
def sprite(nome, testa):
    im = Image.open(D + nome + ".png").convert("RGBA"); a = im.getchannel("A")
    h = int(testa / T[nome][0]); w = int(im.width * h / im.height)
    A = np.asarray(a.resize((max(1, w // K), max(1, h // K)))) > 128
    E = np.zeros_like(A); E[-2:, :] = A[-2:, :]
    if nome not in FRONTE: E[:, :2] |= A[:, :2]; E[:, -2:] |= A[:, -2:]
    E[:2, :] = False
    return A, E, h, w
def win(M, x0, y0):
    c = np.zeros((sh, sw), bool); hh, ww = M.shape
    xs0, ys0 = max(0, x0), max(0, y0); xs1, ys1 = min(sw, x0 + ww), min(sh, y0 + hh)
    if xs1 > xs0 and ys1 > ys0: c[ys0:ys1, xs0:xs1] = M[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    return c
occ = np.zeros((sh, sw), bool); occ[TAGLIO // K:, :] = True
out = []
for nome, testa, fx, fy in P:
    A, E, h, w = sprite(nome, testa)
    top = A.copy(); top[int(A.shape[0] * T[nome][0]):, :] = False
    best = None
    for dy in range(0, 701, 10):
        for dx in range(-260, 261, 10):
            x0 = int((fx + dx - T[nome][1] * w) / K); y0 = (fy + dy) // K
            if (win(E, x0, y0) & ~occ).any(): continue
            t = win(top, x0, y0); v = (t & ~occ).sum() / max(1, top.sum())
            if v < 0.8: continue
            cost = dy + abs(dx) * 1.5
            if best is None or cost < best[0]: best = (cost, dx, dy, round(float(v), 2))
    if best is None: print(nome, "NESSUN POSTO"); continue
    _, dx, dy, v = best
    x0 = int((fx + dx - T[nome][1] * w) / K); y0 = (fy + dy) // K
    occ |= win(A, x0, y0)
    out.append({"nome": nome, "h": h, "x": int(fx + dx - T[nome][1] * w + w / 2), "ytop": fy + dy})
    print(nome, "dx", dx, "dy", dy, "faccia", v)
json.dump(out, open("folla_yt.json" if YT else "folla.json", "w"), indent=1)
