#!/usr/bin/env bash
# Trascrive rap/canto: separa la voce dalla base (UVR MDX Voc_FT) e poi Whisper large-v3.
# Uso: strumenti/trascrivi_rap.sh <audio o video> [cartella_uscita]
# Serve: pip install "audio-separator[cpu]" audioread openai-whisper ; ffmpeg
set -euo pipefail
IN="$1"; OUT="${2:-$(dirname "$IN")/trascrizione}"; mkdir -p "$OUT"
ffmpeg -v error -y -i "$IN" -vn -ac 2 -ar 44100 "$OUT/mix.wav"
audio-separator "$OUT/mix.wav" -m UVR-MDX-NET-Voc_FT.onnx --output_dir "$OUT" --single_stem Vocals --log_level warning
VOC=$(ls "$OUT"/mix_\(Vocals\)*.flac | head -1)
ffmpeg -v error -y -i "$VOC" -ac 1 -ar 16000 "$OUT/voce.wav"
python3 - "$OUT/voce.wav" "$OUT/testo.txt" <<'PY'
import sys, whisper
m = whisper.load_model("large-v3")
r = m.transcribe(sys.argv[1], language="it", fp16=False, condition_on_previous_text=False, temperature=0, word_timestamps=True)
with open(sys.argv[2], "w") as f:
    for s in r["segments"]:
        f.write(f"{s['start']:6.1f}  {s['text'].strip()}\n")
print(open(sys.argv[2]).read())
PY
