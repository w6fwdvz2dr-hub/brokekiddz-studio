#!/bin/bash
# monta.sh python pulito.mp4 dietro davanti sagome uscita.mp4 : 4 parti in parallelo, poi unisce e rimette l'audio originale
Q=$(dirname "$(realpath "$0")"); P=$1 V=$2; T=$(mktemp -d); C=(0 450 915 1370 1825); p=()
for i in 0 1 2 3; do "$P" "$Q/video_completo.py" "$V" "$3" "$4" "$5" "$T/$i.mp4" ${C[i]} ${C[i+1]} & p+=($!); echo "file '$T/$i.mp4'" >> "$T/l.txt"; done
for x in "${p[@]}"; do wait $x || exit 1; done
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -i "$V" -map 0:v -map 1:a -c copy -movflags +faststart "$6" && rm -r "$T"
