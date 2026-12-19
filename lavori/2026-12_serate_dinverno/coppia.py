"""CLOD e Sara vicini: CLOD un filo davanti a Sara. Cerco il posto dove i bordi tagliati
di tutti e due finiscono dietro la fila davanti (o dietro CLOD) e le facce si vedono."""
import sys; sys.argv = ["x", "1929"]
exec(open("folla.py").read().split("# CLOD e Sara insieme")[0])
def win(M, x0, y0):
    c = np.zeros((s, s), bool); hh, ww = M.shape
    xs0, ys0 = max(0, x0), max(0, y0); xs1, ys1 = min(s, x0 + ww), min(s, y0 + hh)
    if xs1 > xs0 and ys1 > ys0: c[ys0:ys1, xs0:xs1] = M[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    return c
def testa(A, f=0.45):
    t = A.copy(); t[int(A.shape[0] * f):, :] = False; return t
best = None
for hc in range(520, 900, 40):
    CA, CE = sprite("clod2", hc); CT = testa(CA)
    for yc in range(200, 1500, 20):
        for xc in range(0, 3000, 20):
            cx0, cy0 = int(xc / K - CA.shape[1] / 2), yc // K
            ct = win(CT, cx0, cy0)
            if ct.sum() < CT.sum() * 0.98: continue
            if (win(CE, cx0, cy0) & ~occ).any(): continue
            cv = (ct & ~occ).sum() / CT.sum()
            if cv < 0.9: continue
            oc = occ | win(CA, cx0, cy0)
            hs = int(hc * 1.05)
            SA, SE = sprite("sara2", hs); ST = testa(SA)
            for dx in list(range(-700, -300, 40)) + list(range(300, 700, 40)):
                for dy in range(-120, 121, 40):
                    sx0, sy0 = int((xc + dx) / K - SA.shape[1] / 2), (yc + dy) // K
                    st = win(ST, sx0, sy0)
                    if st.sum() < ST.sum() * 0.98: continue
                    if (win(SE, sx0, sy0) & ~oc).any(): continue
                    sv = (st & ~oc).sum() / ST.sum()
                    if sv < 0.85: continue
                    sc = min(cv, sv) + hc / 3000
                    if best is None or sc > best[0]: best = (round(sc, 3), hc, xc, yc, hs, xc + dx, yc + dy, round(cv, 2), round(sv, 2))
print(best)
