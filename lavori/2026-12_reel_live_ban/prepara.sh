#!/usr/bin/env bash
# Estrae dalla live (scaricata da Drive) il tratto 2860-2940 s a 30 fps fissi. Uso: ./prepara.sh live.mp4 cartella_lavoro
set -euo pipefail
ffmpeg -v error -y -ss 2860 -t 80 -i "$1" -map 0:v -vf "fps=30:start_time=0" -c:v libx264 -crf 10 -preset veryfast "$2/v.mp4"
ffmpeg -v error -y -ss 2860 -t 80 -i "$1" -map 0:a -ac 2 -ar 48000 "$2/a.wav"
