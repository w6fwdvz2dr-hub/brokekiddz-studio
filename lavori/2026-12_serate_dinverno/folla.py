"""Riempie la folla dietro Ace e dearwave. Ognuno va dietro a tutti quelli già messi:
il bordo tagliato del ritaglio (sotto e ai lati) deve finire tutto dietro qualcuno
o sotto il taglio della neve, e la faccia deve restare visibile."""
import numpy as np, json, sys
from PIL import Image
D = "/home/user/brokekiddz-studio/lavori/2026-12_serate_dinverno/sorgenti/"
S, K = 3000, 4
s = S // K
TAGLIO = int(sys.argv[1])
def sprite(nome, h):
    p = Image.open(D + nome + ".png").convert("RGBA").getchannel("A")
    p = p.resize((max(1, int(p.width * h / p.height / K)), max(1, int(h / K))))
    A = np.asarray(p) > 128
    E = np.zeros_like(A)
    E[-2:, :] = A[-2:, :]                     # bordo sotto
    E[:, :2] |= A[:, :2]; E[:, -2:] |= A[:, -2:]   # bordi laterali del fotogramma
    E[:2, :] = False
    return A, E
def piazza(M, x0, y0):
    c = np.zeros((s, s), bool); h, w = M.shape
    xs0, ys0 = max(0, x0), max(0, y0); xs1, ys1 = min(s, x0 + w), min(s, y0 + h)
    if xs1 > xs0 and ys1 > ys0:
        c[ys0:ys1, xs0:xs1] = M[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    return c
occ = np.zeros((s, s), bool); occ[TAGLIO // K:, :] = True
davanti = [("bayern_pulito", 1300, 1500, 1330), ("ace_vlog", 1320, 860, 1400), ("dear_vlog", 1320, 2140, 1400)]
for n, h, x, y in davanti:
    A, _ = sprite(n, h); occ |= piazza(A, int(x / K - A.shape[1] / 2), int(y / K - A.shape[0] / 2))
# CLOD e Sara insieme: Sara dietro dearwave, CLOD accanto a lei, un po' più avanti
messi = []
for nome, h, xc, ytop in [("clod2", 680, 2760, 1440), ("sara2", 860, 2400, 1090)]:
    A, _ = sprite(nome, h); occ |= piazza(A, int(xc / K - A.shape[1] / 2), ytop // K)
    messi.append({"nome": nome, "h": h, "x": xc, "ytop": ytop, "vis": 1.0})
gente = [ ("bimba", 0, 1500), ("skunk", 2000, 2900), ("reddo", 0, 3000),
         ("ea7", 0, 3000), ("barba", 0, 3000), ("ragazzo435", 0, 3000), ("canotta", 0, 3000),
         ("canotta2", 0, 3000), ("senza", 0, 3000), ("catena", 0, 3000), ("tee", 0, 3000),
         ("cappello", 0, 3000), ("berretto", 0, 3000), ("parco_sx", 0, 3000), ("parco_dx", 0, 3000)]
for nome, xa, xb in gente:
    if nome == 'clod2':
        cx = [m_['x'] for m_ in messi if m_['nome'] == 'sara2'][0]; xa, xb = cx - 800, cx + 800
        sy = [m_['ytop'] for m_ in messi if m_['nome'] == 'sara2'][0]
    best = None
    combos = [(yt, int(np.clip(520 + 0.5 * (yt - 150), 520, 860))) for yt in range(150, 1300, 20)]
    if nome == "XX":
        combos = [(yt, h) for yt in range(150, 1300, 20) for h in range(700, 1101, 50)]
    for ytop, h in combos:
        if nome == 'clod2' and abs(ytop - sy) > 350: continue
        if nome in ("parco_sx", "parco_dx"): h = int(h * 1.5)     # interi: la testa è piccola
        A, E = sprite(nome, h)
        top = A.copy(); top[int(A.shape[0] * (0.25 if nome.startswith("parco") else 0.45)):, :] = False
        nE, nT = E.sum(), top.sum()
        for xc in range(xa, xb, 20):
            x0, y0 = int(xc / K - A.shape[1] / 2), ytop // K
            lim = 0.0 if nome == 'XX' else 0.3
            if x0 + A.shape[1] * lim < 0 or x0 + A.shape[1] * (1 - lim) > s: continue
            h_, w_ = A.shape
            xs0, ys0 = max(0, x0), max(0, y0); xs1, ys1 = min(s, x0 + w_), min(s, y0 + h_)
            sub = occ[ys0:ys1, xs0:xs1]
            Tm = top[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
            if Tm.sum() < nT * 0.98: continue
            Em = E[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
            if (Em & ~sub).any(): continue
            vis = (Tm & ~sub).sum() / max(1, nT)
            if vis < (0.75 if nome == 'sara2' else 0.85): continue
            sc = ytop + 0.08 * abs(xc - 1500) + (0 if nome == 'clod2' else 120 * sum(1 for m_ in messi if abs(m_['x'] - xc) < 380))
            if best is None or sc < best[0]: best = (sc, h, xc, ytop, round(float(vis), 2))
    if best:
        _, h, xc, ytop, vis = best
        A, _ = sprite(nome, h); occ |= piazza(A, int(xc / K - A.shape[1] / 2), ytop // K)
        messi.append({"nome": nome, "h": h, "x": xc, "ytop": ytop, "vis": vis})
    print(nome, best, flush=True)
json.dump(messi, open(D + "../folla.json", "w"), indent=1)
