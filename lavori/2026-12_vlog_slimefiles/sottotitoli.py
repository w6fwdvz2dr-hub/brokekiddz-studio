"""Brucia i sottotitoli sui tagli già esportati.
sottotitoli.json: {"01_napoli_trattoria": [[inizio, fine, "TESTO"], ...], ...}
Uso: python3 sottotitoli.py  -> output/<nome>_sub.mp4
"""
import json, subprocess, pathlib

QUI = pathlib.Path(__file__).parent
FONT = QUI.parents[1] / "brand" / "font"
OUT = QUI / "output"

TESTA = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Anton,130,&H00E6EFF3,&H00E6EFF3,&H000E0E0E,&H960E0E0E,0,0,0,0,100,100,1,0,1,8,4,2,80,80,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def t(s):
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def durata(p):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


def main():
    dati = json.load(open(QUI / "sottotitoli.json"))
    import sys
    if len(sys.argv) > 1:
        dati = {k: v for k, v in dati.items() if k[:2] in sys.argv[1:]}
    for nome, righe in dati.items():
        src = OUT / f"{nome}.mp4"
        fine_max = durata(src) - 3.0  # niente sottotitoli sulla chiusura
        ass = QUI / f"{nome}.ass"
        with open(ass, "w") as f:
            f.write(TESTA)
            for a, b, testo in righe:
                if a >= fine_max:
                    continue
                b = min(b, fine_max)
                f.write(f"Dialogue: 0,{t(a)},{t(b)},S,,0,0,0,,{{\\fad(60,60)}}{testo.upper()}\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src),
                        "-vf", f"ass={ass}:fontsdir={FONT}",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                        "-c:a", "copy", "-movflags", "+faststart",
                        str(OUT / f"{nome}_sub.mp4")], check=True)
        print("ok", nome)


if __name__ == "__main__":
    main()
