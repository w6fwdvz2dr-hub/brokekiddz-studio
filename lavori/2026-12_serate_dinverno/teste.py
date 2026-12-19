"""Misura la testa di ogni ritaglio: dall'alto fino al collo (la riga più stretta
fra la testa e le spalle). Scrive teste.json e un foglio di controllo."""
import numpy as np, json, sys
from PIL import Image, ImageDraw
N = sys.argv[1:]
out = {}; ims = []
for n in N:
    im = Image.open(f"sorgenti/{n}.png").convert("RGBA"); A = np.asarray(im.getchannel("A")) > 128
    w = A.sum(1).astype(float); top = int(np.argmax(w > 0)); H = A.shape[0]
    ws = np.convolve(w, np.ones(9) / 9, "same")
    lo, hi = top + int(0.12 * H), top + int(0.75 * H)
    neck = lo + int(np.argmin(ws[lo:hi]))
    out[n] = {"top": top, "collo": neck, "testa": neck - top, "H": H}
    t = im.copy(); d = ImageDraw.Draw(t)
    d.line([(0, top), (im.width, top)], fill=(255, 0, 0, 255), width=6); d.line([(0, neck), (im.width, neck)], fill=(0, 255, 0, 255), width=6)
    t.thumbnail((260, 300)); ims.append((n, t))
json.dump(out, open("teste.json", "w"), indent=1)
c = Image.new("RGB", (270 * 6, 320 * ((len(ims) + 5) // 6)), (60, 60, 60)); d = ImageDraw.Draw(c)
for i, (n, t) in enumerate(ims):
    x, y = (i % 6) * 270, (i // 6) * 320; c.paste(t, (x, y + 18), t); d.text((x + 3, y + 2), n, fill="yellow")
c.save("/tmp/claude-0/s/032827836786/scratchpad/sdi/teste.jpg")
