# Weather-screen scenes for "serate di inverno": Ace stays real and seated,
# only the room behind him becomes a TV weather map.
# Usage: python render.py 1|2   (needs work/f<n> frames and work/m<n> masks)
import sys, os, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from scipy import ndimage

W, H, FPS = 1920, 1080, 50
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SRC = "input/serate.mov"

SCENES = {
    "1": dict(bg="output/sfondo_1_neve.png", start=37, end=190, t0=38.5,
              bgw=2880, pin=(0.508, 0.596), target=(0.28, 0.50), hand="upleft",
              text="APRILIA: NEVICHERÀ", temp="-2°", appear=41.36, switch=140,
              bar=((20, 60, 130), (60, 130, 220)), box=(235, 245, 255), boxtxt=(20, 60, 130),
              out="output/scena_meteo_1_neve.mp4"),
    "2": dict(bg="output/sfondo_2_sole.png", start=1, end=67, t0=46.46,
              bgw=3000, pin=(0.50, 0.49), target=(0.78, 0.42), hand="right",
              text="STA CAMBIANDO IL TEMPO", temp="+30°", appear=46.75,
              bar=((200, 70, 10), (245, 150, 30)), box=(230, 40, 20), boxtxt=(255, 255, 255),
              out="output/scena_meteo_2_sole.mp4"),
}

def clean_bg(path):
    """Hide the banner baked into the map by mirroring the rows just above it."""
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).copy()
    h = a.shape[0]
    y0, y1 = int(h * 0.78), int(h * 0.97)
    band = a[y0 - (y1 - y0):y0][::-1]
    a[y0:y1] = band
    out = Image.fromarray(a)
    blur = out.filter(ImageFilter.GaussianBlur(6))
    m = Image.new("L", out.size, 0)
    ImageDraw.Draw(m).rectangle([0, y0 - 20, out.size[0], h], fill=255)
    return Image.composite(blur, out, m.filter(ImageFilter.GaussianBlur(20)))

def place_bg(cfg):
    bg = clean_bg(cfg["bg"])
    w = cfg["bgw"]; h = round(w * 9 / 16)
    bg = bg.resize((w, h), Image.LANCZOS)
    ox = int(cfg["pin"][0] * w - cfg["target"][0] * W)
    oy = int(cfg["pin"][1] * h - cfg["target"][1] * H)
    bg = bg.crop((ox, oy, ox + W, oy + H)).filter(ImageFilter.GaussianBlur(1.2))
    return ImageEnhance.Brightness(bg).enhance(0.82)

def biggest(mask):
    lab, n = ndimage.label(mask > 100)
    if n <= 1:
        return mask
    sizes = ndimage.sum(np.ones_like(mask), lab, range(1, n + 1))
    keep = lab == (1 + int(np.argmax(sizes)))
    keep = ndimage.binary_dilation(keep, iterations=6)
    return np.where(keep, mask, 0)

def lower_third(cfg, k):
    """k = 0..1 slide-in progress. Returns RGBA overlay."""
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if k <= 0:
        return o
    e = 1 - (1 - min(k, 1)) ** 3
    d = ImageDraw.Draw(o)
    f = ImageFont.truetype(FONT, 78)
    ft = ImageFont.truetype(FONT, 70)
    tw = d.textlength(cfg["text"], font=f)
    bx0, by0, bh = 110, int(H * 0.79), 118
    bx1 = bx0 + tw + 90
    shift = int((1 - e) * -(bx1 + 400))
    c0, c1 = cfg["bar"]
    for x in range(int(bx1 - bx0)):
        t = x / max(1, bx1 - bx0)
        col = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3)) + (235,)
        d.line([(bx0 + x + shift, by0), (bx0 + x + shift, by0 + bh)], fill=col)
    d.rectangle([bx0 + shift, by0, bx1 + shift, by0 + 6], fill=(255, 255, 255, 220))
    d.text((bx0 + 45 + shift, by0 + bh / 2), cfg["text"], font=f, fill=(255, 255, 255, 255), anchor="lm")
    tb = d.textlength(cfg["temp"], font=ft) + 70
    d.rounded_rectangle([bx1 + 18 + shift, by0, bx1 + 18 + tb + shift, by0 + bh], 14, fill=cfg["box"] + (245,))
    d.text((bx1 + 18 + tb / 2 + shift, by0 + bh / 2), cfg["temp"], font=ft, fill=cfg["boxtxt"] + (255,), anchor="mm")
    return o

def find_hand(m, mode):
    ys, xs = np.nonzero(m[::4, ::4] > 120)
    if not len(xs):
        return None
    xs, ys = xs * 4, ys * 4
    if mode == "right":
        sel = xs >= np.percentile(xs, 99.5)
        p = np.array([xs[sel].mean(), ys[sel].mean()])
        return p if p[1] > 0.36 * m.shape[0] else None
    else:
        sc = xs + ys
        sel = sc <= np.percentile(sc, 0.5)
    return np.array([xs[sel].mean(), ys[sel].mean()])

def draw_stick(frame, hand, pin, length=330):
    """Thin black pointer held in the hand, aimed at the Aprilia pin."""
    hand = np.asarray(hand, float); d = np.asarray(pin, float) - hand
    dist = np.linalg.norm(d)
    if dist < 1:
        return frame
    u = d / dist
    L = min(length, dist - 10)
    a = hand - u * 25
    b = hand + u * L
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.line([tuple(a + [3, 4]), tuple(b + [3, 4])], fill=(0, 0, 0, 90), width=10)
    dr.line([tuple(a), tuple(b)], fill=(18, 18, 18, 255), width=9)
    dr.line([tuple(a - [0, 2]), tuple(b - [0, 2])], fill=(90, 90, 90, 200), width=2)
    dr.ellipse([b[0] - 7, b[1] - 7, b[0] + 7, b[1] + 7], fill=(215, 215, 210, 255))
    return Image.alpha_composite(frame, ov.filter(ImageFilter.GaussianBlur(0.8)))

def main(n):
    cfg = SCENES[n]
    bg = place_bg(cfg)
    bga = np.asarray(bg).astype(np.float32)
    px, py = int(cfg["target"][0] * W), int(cfg["target"][1] * H)
    hand = None
    out = f"work/c{n}"
    os.makedirs(out, exist_ok=True)
    for i in range(cfg["start"], cfg["end"] + 1):
        t = cfg["t0"] + (i - 1) / FPS
        if i < cfg.get("switch", 0):
            # before "il meteo": untouched original shot
            Image.open(f"work/f{n}/{i:04d}.jpg").save(f"{out}/{i:04d}.jpg", quality=93)
            continue
        im = np.asarray(Image.open(f"work/f{n}/{i:04d}.jpg").convert("RGB")).astype(np.float32)
        m0 = np.asarray(Image.open(f"work/a{n}/{i:04d}.png").convert("L"))
        m = np.asarray(Image.fromarray(m0).filter(ImageFilter.GaussianBlur(1.5)))
        a = (m.astype(np.float32) / 255)[..., None]
        frame = Image.fromarray((im * a + bga * (1 - a)).clip(0, 255).astype(np.uint8)).convert("RGBA")
        hp = find_hand(m0, cfg["hand"])
        if hp is None:
            hand = None
        else:
            hand = hp if hand is None or np.linalg.norm(hp - hand) > 150 else 0.6 * hand + 0.4 * hp
            frame = draw_stick(frame, hand, (px, py))
        k = (t - cfg["appear"]) / 0.22
        if k > 0:
            # pulsing ring on Aprilia, drawn behind Ace
            ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            rd = ImageDraw.Draw(ring)
            ph = ((t - cfg["appear"]) * 1.6) % 1
            r = 18 + ph * 70
            rd.ellipse([px - r, py - r, px + r, py + r], outline=(255, 60, 60, int(255 * (1 - ph))), width=7)
            ra = np.asarray(ring).astype(np.float32)
            fa = np.asarray(frame).astype(np.float32)
            al = (ra[..., 3:4] / 255) * (1 - a)
            fa[..., :3] = fa[..., :3] * (1 - al) + ra[..., :3] * al
            frame = Image.fromarray(fa.clip(0, 255).astype(np.uint8))
        frame = Image.alpha_composite(frame, lower_third(cfg, k))
        sw = cfg.get("switch")
        if sw and i - sw < 3:  # short TV-switch flash on the cut to the map
            frame = Image.blend(frame.convert("RGB"), Image.new("RGB", frame.size, (235, 245, 255)), [0.7, 0.4, 0.15][i - sw]).convert("RGBA")
        frame.convert("RGB").save(f"{out}/{i:04d}.jpg", quality=93)
    dur = (cfg["end"] - cfg["start"] + 1) / FPS
    ss = cfg["t0"] + (cfg["start"] - 1) / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(cfg["start"]),
                    "-i", f"{out}/%04d.jpg", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", SRC,
                    "-map", "0:v", "-map", "1:a", "-vf", "noise=alls=6:allf=t,format=yuv420p",
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", cfg["out"]], check=True)
    print(cfg["out"], round(dur, 2), "s")

if __name__ == "__main__":
    main(sys.argv[1])
