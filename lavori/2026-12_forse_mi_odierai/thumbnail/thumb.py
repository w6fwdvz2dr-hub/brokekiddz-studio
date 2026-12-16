"""Custom thumbnail YouTube 1280x720 per il visual di «forse mi odierai». Scritte bianche (crema)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S = "/tmp/claude-0/s/032827836786/scratchpad/thumb"; BR = "/home/user/brokekiddz-studio/brand"
OUT = "/home/user/brokekiddz-studio/lavori/2026-12_forse_mi_odierai/thumbnail"
CREMA = (243, 239, 230)
def font(size):
    f = ImageFont.truetype(f"{BR}/font/Unbounded-VF.ttf", size)
    f.set_variation_by_axes([800]); return f
def grana(im, k=10):
    a = np.asarray(im).astype(np.int16); n = np.random.default_rng(1).normal(0, k, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))
def base(f, box):
    im = Image.open(f"{S}/{f}").convert("RGB").crop(box).resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    return im
def sfuma_basso(im, h0, alpha=0.75):
    g = Image.new("L", (1, 720), 0)
    for y in range(720): g.putpixel((0, y), int(255 * alpha * max(0, (y - h0) / (720 - h0)) ** 1.3))
    nero = Image.new("RGB", im.size, (14, 14, 14))
    return Image.composite(nero, im, g.resize(im.size))
def testo(im, righe, x, y, size, step):
    d = ImageDraw.Draw(im); f = font(size)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for k, r in enumerate(righe):
        ds.text((x + 5, y + k * step + 7), r, font=f, fill=(0, 0, 0, 180))
    im.paste(Image.alpha_composite(im.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(8))).convert("RGB"))
    d = ImageDraw.Draw(im)
    for k, r in enumerate(righe): d.text((x, y + k * step), r, font=f, fill=CREMA)
def logo(im, x, y, h=64):
    lg = Image.open(f"{BR}/loghi/BK_B-stella_crema.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
    lg = lg.resize((int(lg.width * h / lg.height), h)); r = im.convert("RGBA"); r.alpha_composite(lg, (x, y)); return r.convert("RGB")

# A: tu sull'autobus che ridi; scritta su una riga in basso, sotto i mento, che esce dai bordi
im = base("f_2739.3.jpg", (0, 0, 1920, 1080))
im = sfuma_basso(im, 430, 0.85)
f = font(104); w = ImageDraw.Draw(im).textlength("FORSE MI ODIERAI", font=f)
testo(im, ["FORSE MI ODIERAI"], int((1280 - w) / 2), 596, 104, 0)
im = logo(im, 1160, 40)
grana(im).save(f"{OUT}/thumbnail.jpg", quality=92)
