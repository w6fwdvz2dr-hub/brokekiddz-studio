#!/usr/bin/env python3
"""SLIME FILES 001, clip verticali stile A (decisione dearwave 11.12):
niente titolo, la frase vera fa da aggancio; etichetta piccola fissa in alto;
immagine 3:4 su fondo nero col B★ in alto (decisione dearwave); sottotitoli a pagine di poche parole,
parola attiva in rosso; niente cartello finale (la clip va in loop).
Testi e tempi in testi_v2.json (tempi in secondi dall'inizio del taglio).
Uso: python3 serie_v2.py <vlog.mov> [numeri]
"""
import os, sys, json, subprocess
from PIL import Image, ImageDraw, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(QUI, "..", "..", "brand", "font")
OUT = os.path.join(QUI, "output_v2")
TMP = os.path.join(QUI, "tmp")
W, H = 1080, 1920
FW, FH, FY = 810, 1440, 380
CREMA = (243, 239, 230, 255)
ROSSO_ASS = "&H00362FD0&"   # #D02F36 in BGR
CREMA_ASS = "&H00E6EFF3&"

TESTA = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Anton,108,&H00E6EFF3,&H00E6EFF3,&H000E0E0E,&H960E0E0E,0,0,0,0,100,100,1,0,1,7,3,2,100,180,470,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def tc(s):
    h, s = divmod(max(s, 0), 3600)
    m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def scrivi_ass(pagine, path):
    """Una riga per parola: la pagina intera, la parola che si sta dicendo in rosso.
    Ogni pagina resta almeno 0,67 s (20 fotogrammi) e fino all'inizio della successiva se vicina."""
    with open(path, "w") as f:
        f.write(TESTA)
        for i, p in enumerate(pagine):
            fine_pag = max(p[-1][2], p[0][1] + 0.67)
            if i + 1 < len(pagine) and pagine[i + 1][0][1] - fine_pag < 0.25:
                fine_pag = pagine[i + 1][0][1]
            for j, (_, a, b) in enumerate(p):
                b = fine_pag if j == len(p) - 1 else p[j + 1][1]
                testo = " ".join((r"{\c" + ROSSO_ASS + "}" + w + r"{\c" + CREMA_ASS + "}") if k == j else w
                                 for k, (w, _, _) in enumerate(p))
                f.write(f"Dialogue: 0,{tc(a)},{tc(b)},S,,0,0,0,,{testo}\n")


def png_etichetta(path):
    """Fascia nera in alto: B★ crema al centro e sotto l'etichetta piccola."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lg = Image.open(os.path.join(QUI, "..", "..", "brand", "loghi", "BK_B-stella_crema.png"))
    lw = 260
    lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, ((W - lw) // 2, 108))   # area di rispetto: meta altezza sopra l etichetta
    f = ImageFont.truetype(os.path.join(FONT, "SpaceMono-Bold.ttf"), 30)
    t = "SLIME FILES 001 · SU YOUTUBE"
    d.text(((W - d.textlength(t, font=f)) / 2, FY - 62), t, font=f, fill=CREMA)
    im.save(path)


def rendi(src, n, c):
    os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    et, ass = os.path.join(TMP, "etichetta_v2.png"), os.path.join(TMP, f"sub_v2_{n}.ass")
    png_etichetta(et)
    scrivi_ass(c["pagine"], ass)
    durata = sum(b - a for a, b in c["seg"])
    cw, cx = 608, c["cx"]
    x = f"(iw-{cw})*{cx}"
    fx = f"(iw-{FW})*{0.5 + (cx - 0.5) * 0.5}"
    parti, cat = [], ""
    for i, (a, b) in enumerate(c["seg"]):
        parti += ["-ss", f"{a}", "-t", f"{b - a}", "-i", src]
        cat += (f"[{i}:v]crop={FW}:ih:{fx}:0,scale={W}:{FH}:flags=lanczos,setsar=1,"
                f"pad={W}:{H}:0:{FY}:color=0x0E0E0E,fps=30[v{i}];"
                f"[{i}:a]afade=t=in:d=0.05,afade=t=out:st={b - a - 0.08}:d=0.08[a{i}];")
    k = len(c["seg"])
    cat += "".join(f"[v{i}][a{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=1[v][a];"
    cat += (f"[v][{k}:v]overlay=0:0[v1];[v1]ass={ass}:fontsdir={FONT}[vo];"
            f"[a]loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
    out = os.path.join(OUT, f"{int(n):02d}_{c['nome']}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + parti +
                   ["-loop", "1", "-t", f"{durata}", "-i", et, "-filter_complex", cat,
                    "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-t", f"{durata}", out], check=True)
    print("  ->", out, f"{durata:.1f}s")


if __name__ == "__main__":
    testi = json.load(open(os.path.join(QUI, "testi_v2.json")))
    for n in (sys.argv[2:] or sorted(testi)):
        rendi(sys.argv[1], n, testi[n])
