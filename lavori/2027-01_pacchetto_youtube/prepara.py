"""Prepara i materiali: stella vettoriale, retino termico, minicam pulita.
Uso: python3 prepara.py <live.mp4> <cartella_lavoro>   (i fotogrammi della live NON vanno nel repo)"""
import subprocess, sys, os
import numpy as np, cv2
from PIL import Image
QUI = os.path.dirname(os.path.abspath(__file__))
CAM = (0, 526, 343, 194)          # misura vera della minicam nella live 1280x720

def fotogramma(live, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", live, "-frames:v", "1", out], check=True, stdin=subprocess.DEVNULL)

def stella_svg(png, out):
    a = np.array(Image.open(png).convert("RGBA"))[..., 3]
    a = cv2.copyMakeBorder(a, 4, 4, 4, 4, cv2.BORDER_CONSTANT)
    a = cv2.GaussianBlur(cv2.resize(a, None, fx=6, fy=6, interpolation=cv2.INTER_CUBIC), (0, 0), 4)
    cs, _ = cv2.findContours((a > 127).astype("uint8"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 1.6, True)[:, 0] / 6 - 4
    x0, y0 = c.min(0); w, h = c.max(0) - c.min(0)
    d = "M" + "L".join(f"{x-x0:.2f} {y-y0:.2f}" for x, y in c) + "Z"
    open(out, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}"><path d="{d}"/></svg>')

def retino(src, out, largo=640, box=None, gamma=.75):
    """Stampa termica: 1 bit, nero su trasparente, punti grossi."""
    im = Image.open(src).convert("L")
    if box: im = im.crop(box)
    im = im.resize((largo, round(largo * im.height / im.width)), Image.LANCZOS)
    g = np.asarray(im).astype(float); lo, hi = np.percentile(g, (2, 97))
    g = np.clip((g - lo) / (hi - lo), 0, 1) ** gamma
    g = np.clip(g + .55 * (g - cv2.GaussianBlur(g, (0, 0), 4)), 0, 1)
    bn = np.asarray(Image.fromarray((g * 255).astype("uint8")).convert("1"))
    px = np.zeros((*bn.shape, 4), "uint8"); px[..., :3] = 14; px[..., 3] = np.where(bn, 0, 255)
    Image.fromarray(px).resize((bn.shape[1] * 3, bn.shape[0] * 3), Image.NEAREST).save(out)

def sorveglianza_np(im, hi=None, r=None, t=0):
    "un fotogramma della minicam (RGB) -> 1920x1080 da telecamera di sorveglianza"
    r = r or np.random.default_rng(7); c = im.astype(float); im = np.ascontiguousarray(im)
    # la brace resta rossa, unico colore: accesa (non il rosso scuro del giubbotto) e piccola
    m = ((c[..., 0] > 150) & (c[..., 0] - c[..., 1:].max(-1) > 38)).astype("uint8")
    k, et, st, _ = cv2.connectedComponentsWithStats(m)
    for q in range(1, k):
        if st[q, 4] > 90: m[et == q] = 0
    m = cv2.dilate(m, np.ones((3, 3), "uint8"))
    b = np.clip(cv2.resize(cv2.GaussianBlur(m.astype(float), (0, 0), .9), (1920, 1080), interpolation=cv2.INTER_CUBIC) * 1.5, 0, 1)
    g = cv2.cvtColor(cv2.bilateralFilter(im, 5, 14, 3), cv2.COLOR_RGB2GRAY).astype(float) / 255
    hi = hi or np.percentile(g, 99.3); g = np.clip((g - .015) / (hi - .015), 0, 1) ** .72
    g = cv2.resize(g, (1920, 1080), interpolation=cv2.INTER_CUBIC)
    g = np.clip(g + .6 * (g - cv2.GaussianBlur(cv2.resize(g, (480, 270)), (0, 0), 1.5).repeat(4, 0).repeat(4, 1)), 0, 1)
    n = cv2.resize(r.normal(0, 1, (540, 960)), (1920, 1080), interpolation=cv2.INTER_LINEAR)
    y = np.arange(1080); banda = np.exp(-(((y - (t * 260) % 1400 + 160) / 70.) ** 2)) * .05      # fascia che scorre
    g = np.clip(g + n * .055 + banda[:, None], 0, 1) * np.where(y % 4 < 2, 1, .74)[:, None]
    nero, crema = np.array([14, 14, 14.]), np.array([243, 239, 230.]); g = g[..., None]; b = b[..., None]
    rosso = np.clip(np.array([208, 47, 54.]) * (.8 + .5 * g), 0, 255)
    rosso += (crema - rosso) * np.clip((b - .8) * 5, 0, 1) * np.clip((g - .5) * 2, 0, 1) * .8     # cuore crema
    return ((nero + (crema - nero) * g) * (1 - b) + rosso * b).astype("uint8")

def sorveglianza(src, out):
    x, y, w, h = CAM
    Image.fromarray(sorveglianza_np(np.asarray(Image.open(src).convert("RGB"))[y + 1:y + h, x:x + w])).save(out)

def grana(out):
    r = np.random.default_rng(3); n = r.normal(0, 1, (540, 960))
    px = np.zeros((540, 960, 4), "uint8"); px[..., :3] = np.where(n > 0, 243, 14)[..., None]
    px[..., 3] = np.clip(np.abs(n) * 13, 0, 46)
    Image.fromarray(px).resize((1920, 1080), Image.BICUBIC).save(out)

if __name__ == "__main__":
    live, W = sys.argv[1:3]; os.makedirs(W, exist_ok=True)
    grana(f"{QUI}/grafica/grana.png")
    T = dict(scale=6680, scale2=7863, porta=7893, tavola=10220, forno=6930, vetro=7908.2, ringhiera=6580, tiro=6807.5, tiro2=7111.5)
    for k, t in T.items(): fotogramma(live, t, f"{W}/{k}.png")
    for k in ("scale", "scale2", "tavola", "forno"): retino(f"{W}/{k}.png", f"{W}/{k}_r.png")
    for k in ("tiro", "tiro2"): sorveglianza(f"{W}/{k}.png", f"{W}/{k}_s.png")
