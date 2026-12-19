#!/usr/bin/env python3
"""Cover Spotify 3000x3000 «Le Serate di Inverno», stile locandina anni '80
(spunto: Vacanze di Natale, 1983): cielo blu, vortice di neve con i ragazzi che ci
ruzzolano dentro, pendio bianco in basso col titolo del video."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S = 3000
rng = np.random.default_rng(3)
B = "/home/user/brokekiddz-studio/brand"

# cielo
y = np.linspace(0, 1, S)[:, None]; x = np.linspace(0, 1, S)[None, :]
top = np.array([10, 40, 120]); bot = np.array([70, 140, 225])
t = np.clip(y * 0.8 + x * 0.35, 0, 1)[..., None]
sky = top * (1 - t) + bot * t
img = Image.fromarray(sky.astype(np.uint8)).convert("RGBA")

# vortice di neve: tanti archi bianchi a spirale
sw = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(sw)
cx, cy = 1500, 1150
for i in range(320):
    th0 = rng.uniform(0, 4 * math.pi); L = rng.uniform(0.4, 1.4); r0 = rng.uniform(120, 260)
    k = rng.uniform(95, 115); w = int(rng.uniform(6, 50)); al = int(rng.uniform(70, 210))
    pts = [(cx + (r0 + k * th) * math.cos(th), cy + 0.85 * (r0 + k * th) * math.sin(th))
           for th in np.linspace(th0, th0 + L, 40)]
    d.line(pts, fill=(255, 255, 255, al), width=max(int(w * (1.3 - (r0 + k * th0) / 1700)), 3), joint="curve")
sw = sw.filter(ImageFilter.GaussianBlur(6))
# nucleo di neve
core = Image.new("L", (S, S)); ImageDraw.Draw(core).ellipse((cx - 700, cy - 600, cx + 700, cy + 600), fill=200)
core = core.filter(ImageFilter.GaussianBlur(160))
img.alpha_composite(Image.merge("RGBA", (Image.new("L", (S, S), 245),) * 3 + (core,)))
img.alpha_composite(sw)
# spruzzi
sp = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(sp)
for i in range(2600):
    a = rng.uniform(0, 2 * math.pi); r = abs(rng.normal(1000, 380))
    px, py = cx + r * math.cos(a), cy + 0.85 * r * math.sin(a); s = rng.uniform(2, 11)
    d.ellipse((px - s, py - s, px + s, py + s), fill=(255, 255, 255, int(rng.uniform(120, 255))))
img.alpha_composite(sp)

def dipinto(p):
    im = Image.open(p).convert("RGBA")
    rgb = cv2.cvtColor(np.asarray(im.convert("RGB")), cv2.COLOR_RGB2BGR)
    st = cv2.stylization(rgb, sigma_s=25, sigma_r=0.22)
    mix = cv2.addWeighted(rgb, 0.45, st, 0.55, 0)
    out = Image.fromarray(cv2.cvtColor(mix, cv2.COLOR_BGR2RGB))
    out = ImageEnhance.Color(out).enhance(1.25); out = ImageEnhance.Contrast(out).enhance(1.12)
    out.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(1.5)))
    return out

def metti(nome, h, ang, cx_, cy_, sfuma=0.0):
    p = dipinto(f"sorgenti/{nome}.png")
    if sfuma:  # bordi tagliati del fotogramma: sfumano nella neve
        A = np.asarray(p.getchannel("A")).astype(np.float32)
        H, W = A.shape; yy = np.arange(H)[:, None] / H; xx = np.arange(W)[None, :] / W
        f = np.clip((1 - yy) / sfuma, 0, 1) * np.clip(xx / 0.08, 0, 1) * np.clip((1 - xx) / 0.08, 0, 1)
        p.putalpha(Image.fromarray((A * f).astype(np.uint8)))
    p = p.resize((int(p.width * h / p.height), h), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC)
    # ombra leggera
    sh = Image.new("RGBA", p.size, (10, 30, 80, 0)); sh.putalpha(p.getchannel("A").point(lambda v: v * 0.35))
    sh = sh.filter(ImageFilter.GaussianBlur(25))
    img.alpha_composite(sh, (int(cx_ - p.width / 2 + 25), int(cy_ - p.height / 2 + 35)))
    img.alpha_composite(p, (int(cx_ - p.width / 2), int(cy_ - p.height / 2)))

# piccoli dietro, grandi davanti
metti("cappello", 760, 28, 560, 520, 0.35)
metti("bayern", 720, -22, 2480, 430, 0.3)
metti("tee", 900, 35, 2600, 1350, 0.25)
metti("dear", 1500, -14, 980, 1180)
metti("ace", 1280, 16, 2020, 1020)

# pendio di neve in basso
m = Image.new("L", (S, S)); ImageDraw.Draw(m).polygon([(0, 1850), (S, 1500), (S, S), (0, S)], fill=255)
m = m.filter(ImageFilter.GaussianBlur(10))
snow = np.full((S, S, 3), (246, 244, 240), np.float32)
snow -= np.clip((np.arange(S)[:, None, None] - 1600) / 1400, 0, 1) * 0 + rng.normal(0, 3, (S, S, 1))
img.alpha_composite(Image.merge("RGBA", (*Image.fromarray(np.clip(snow, 0, 255).astype(np.uint8)).split(), m)))
# polvere di neve sul bordo del pendio
sp = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(sp)
for i in range(1500):
    px = rng.uniform(0, S); py = 1850 - 350 * px / S + rng.normal(0, 70); s = rng.uniform(3, 14)
    d.ellipse((px - s, py - s, px + s, py + s), fill=(255, 255, 255, int(rng.uniform(150, 255))))
img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(1.5)))

# titolo del video (scontornato dal fondo bianco)
tt = np.asarray(Image.open("sorgenti/titolo_su_bianco.png").convert("RGB")).astype(np.float32)
a = np.clip((np.max((255 - tt) / 255, axis=2) - 0.04) / 0.96, 0, 1)
col = np.where(a[..., None] > 0, (tt - 255 * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0)
tit = Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), "RGBA")
tit = tit.crop(Image.fromarray((a > 0.3).astype(np.uint8) * 255).getbbox())
tw = 1750; tit = tit.resize((tw, int(tit.height * tw / tit.width)), Image.LANCZOS)
img.alpha_composite(tit, ((S - tw) // 2, 1810))

# nomi in blu come l'ombra del titolo
dd = ImageDraw.Draw(img); blu = (52, 58, 170)
f1 = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", 130); f2 = ImageFont.truetype(f"{B}/font/Anton-Regular.ttf", 85)
for txt, f, yy in [("ACE SAVOIA  ·  DEARWAVE", f1, 2730), ("prod. DJURANN", f2, 2865)]:
    w = dd.textlength(txt, font=f); dd.text(((S - w) / 2, yy), txt, font=f, fill=blu)

out = np.asarray(img.convert("RGB")).astype(np.float32) + rng.normal(0, 7, (S, S, 1))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save("output/cover_serate_di_inverno_locandina_3000.jpg", quality=95)
print("ok")
