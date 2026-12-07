#!/usr/bin/env python3
"""Tagli promo del vlog SLIME FILES 001 (YouTube) per TikTok e Reel, 9:16 1080x1920.

Ogni taglio: segmenti dal vlog, ritaglio verticale, aggancio in alto nei primi secondi,
chiusura "SLIME FILES 001 / CERCALO SU YOUTUBE" negli ultimi 3 s. Audio originale, -14 LUFS.
Uso: python3 tagli.py <vlog.mov> [numeri tagli]
"""
import os, sys, subprocess, json
from PIL import Image, ImageDraw, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(QUI, "..", "..", "brand", "font")
OUT = os.path.join(QUI, "output")
TMP = os.path.join(QUI, "tmp")
W, H = 1080, 1920
CREMA = (243, 239, 230, 255)
ROSSO = (208, 47, 54, 255)

# (inizio, fine) in secondi sul vlog; cx = centro del ritaglio verticale (0-1)
TAGLI = {
    1: {"nome": "napoli_trattoria", "seg": [(39 * 60 + 24, 40 * 60 + 4)], "cx": 0.5,
        "aggancio": ["A NAPOLI", "TI CANTANO", "A TAVOLA"]},
    2: {"nome": "napoli_signore", "seg": [(41 * 60 + 36, 42 * 60 + 9)], "cx": 0.5,
        "aggancio": ["NAPOLI", "CI HA ACCOLTO", "COSÌ"]},
    3: {"nome": "nuova_roma_live", "seg": [(26 * 60 + 56, 27 * 60 + 8), (27 * 60 + 38, 27 * 60 + 58)], "cx": 0.5,
        "aggancio": ["NUOVA ROMA", "LIVE"]},
    4: {"nome": "grigliata", "seg": [(935, 965)], "cx": 0.5,
        "aggancio": ["NOTTE", "DI GRIGLIATA"]},
    5: {"nome": "intro_aprilia", "seg": [(3, 36)], "cx": 0.5,
        "aggancio": ["IL VLOG", "DI APRILIA"]},
    6: {"nome": "studio", "seg": [(117.5, 141)], "cx": 0.5,
        "aggancio": ["COSÌ NASCE", "UN PEZZO"]},
    7: {"nome": "clod_saltarelli", "seg": [(140.5, 144.5), (149, 178)], "cx": 0.5,
        "aggancio": ["CLOD", "A SALTARELLI"]},
    8: {"nome": "il_covo", "seg": [(1265, 1305)], "cx": 0.6,
        "aggancio": ["IL COVO"]},
    9: {"nome": "quartiere_primo", "seg": [(220, 254)], "cx": 0.55,
        "aggancio": ["QUARTIERE", "PRIMO"]},
    10: {"nome": "centro_commerciale", "seg": [(342, 382)], "cx": 0.5,
         "aggancio": ["AL CENTRO", "COMMERCIALE"]},
    11: {"nome": "treno_napoli", "seg": [(2007, 2022), (2037, 2054)], "cx": 0.5,
         "aggancio": ["SI PARTE", "PER NAPOLI"]},
    12: {"nome": "napoli_chiosco", "seg": [(2836, 2876)], "cx": 0.5,
         "aggancio": ["È UN'OFFERTA,", "UN'OFFERTA!"]},
    13: {"nome": "napoli_notte", "seg": [(2681, 2710), (2722, 2734)], "cx": 0.45,
         "aggancio": ["NAPOLI", "DI NOTTE"]},
    14: {"nome": "napoli_interviste", "seg": [(2932, 2951)], "cx": 0.45,
         "aggancio": ["INTERVISTE", "A NAPOLI"]},
}


def anton(s):
    return ImageFont.truetype(os.path.join(FONT, "Anton-Regular.ttf"), s)


def mono(s):
    return ImageFont.truetype(os.path.join(FONT, "SpaceMono-Bold.ttf"), s)


def spaziato(d, xy, txt, f, fill, tr):
    x, y = xy
    for c in txt:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + tr


def larg(d, txt, f, tr):
    return sum(d.textlength(c, font=f) for c in txt) + tr * (len(txt) - 1)


def png_aggancio(righe, path):
    """Testo grande Anton crema, in alto (fuori dalla zona interfaccia di TikTok), con ombra."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # sfumatura scura dall'alto: il testo si legge anche su fondi chiari (schermi, cieli)
    sf = Image.new("L", (1, H), 0)
    for yy in range(H):
        sf.putpixel((0, yy), int(175 * max(0.0, 1 - yy / 1050) ** 1.2))
    nero = Image.new("RGBA", (W, H), (14, 14, 14, 255))
    nero.putalpha(sf.resize((W, H)))
    im.alpha_composite(nero)
    d = ImageDraw.Draw(im)
    f = anton(170)
    y = 300
    for r in righe:
        while d.textlength(r, font=f) > W - 140:
            f = anton(f.size - 6)
    for r in righe:
        x = (W - d.textlength(r, font=f)) / 2
        for dx, dy in ((5, 6), (3, 3)):
            d.text((x + dx, y + dy), r, font=f, fill=(14, 14, 14, 170))
        d.text((x, y), r, font=f, fill=CREMA)
        y += int(f.size * 1.08)
    im.save(path)


def png_chiusura(path):
    im = Image.new("RGBA", (W, H), (14, 14, 14, 170))
    d = ImageDraw.Draw(im)
    f = anton(210)
    for i, r in enumerate(["SLIME", "FILES 001"]):
        while d.textlength(r, font=f) > W - 120:
            f = anton(f.size - 6)
    y = 620
    for r in ["SLIME", "FILES 001"]:
        d.text(((W - d.textlength(r, font=f)) / 2, y), r, font=f, fill=CREMA)
        y += int(f.size * 1.05)
    d.rectangle([140, y + 30, W - 140, y + 36], fill=ROSSO)
    fm = mono(44)
    t = "CERCALO SU YOUTUBE"
    spaziato(d, ((W - larg(d, t, fm, 8)) / 2, y + 70), t, fm, CREMA, 8)
    lg = Image.open(os.path.join(QUI, "..", "..", "brand", "loghi", "BK_B-stella_crema.png"))
    lw = 200
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, ((W - lw) // 2, 380))
    im.save(path)


def rendi(src, n):
    t = TAGLI[n]
    os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    ag, ch = os.path.join(TMP, f"ag_{n}.png"), os.path.join(TMP, "chiusura.png")
    png_aggancio(t["aggancio"], ag)
    png_chiusura(ch)
    durata = sum(b - a for a, b in t["seg"])
    # ritaglio 9:16 dal 16:9 (608x1080) poi 1080x1920
    cw = 608
    x = f"(iw-{cw})*{t['cx']}"
    parti, cat = [], ""
    for i, (a, b) in enumerate(t["seg"]):
        parti += ["-ss", f"{a}", "-t", f"{b - a}", "-i", src]
        cat += f"[{i}:v]crop={cw}:ih:{x}:0,scale={W}:{H}:flags=lanczos,setsar=1,fps=30[v{i}];"
        cat += f"[{i}:a]afade=t=in:d=0.08,afade=t=out:st={b - a - 0.08}:d=0.08[a{i}];"
    k = len(t["seg"])
    cat += "".join(f"[v{i}][a{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=1[v][a];"
    ia, ic = k, k + 1
    fade_ag = 3.2
    cat += (f"[{ia}:v]format=rgba,fade=t=out:st={fade_ag}:d=0.4:alpha=1[ag];"
            f"[{ic}:v]format=rgba,fade=t=in:st={durata - 3.0}:d=0.35:alpha=1[ch];"
            f"[v][ag]overlay=0:0:enable='lt(t,{fade_ag + 0.4})'[v1];"
            f"[v1][ch]overlay=0:0:enable='gte(t,{durata - 3.0})'[vo];"
            f"[a]loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
    out = os.path.join(OUT, f"{n:02d}_{t['nome']}.mp4")
    cmd = (["ffmpeg", "-v", "error", "-y"] + parti +
           ["-loop", "1", "-t", f"{durata}", "-i", ag, "-loop", "1", "-t", f"{durata}", "-i", ch,
            "-filter_complex", cat, "-map", "[vo]", "-map", "[ao]",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
            "-t", f"{durata}", out])
    subprocess.run(cmd, check=True)
    print("  ->", out, f"{durata:.0f}s")


if __name__ == "__main__":
    src = sys.argv[1]
    for n in ([int(a) for a in sys.argv[2:]] or sorted(TAGLI)):
        rendi(src, n)
