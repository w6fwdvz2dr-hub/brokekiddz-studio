# Reel «conto i miei sbagli» — dalla prova sbagliata al pezzo finito
- Video: `output/conto_i_miei_sbagli_reel.mp4` (1080x1920, 30 fps, 43 s) · cover: `output/cover.jpg` (= 1250 ms)
- Didascalia: `output/didascalia_instagram.txt` · parole da confermare: `output/parole_da_controllare.md`
- Testi e tempi: `testo/parole.json`. Si corregge lì e si rilancia `reel.py`.

Rifare i pezzi (la live non sta nella repo: Drive 1I1uX8EIkwTdlBQ9WEmkHweES45lIqe8a), con i nomi A B C D:

    for r in "A 8295 21" "B 8717 35" "C 8802 26" "D 9321 41"; do set -- $r
    ffmpeg -ss $2 -i live.mp4 -t $3 -vf fps=30 -c:v libx264 -crf 12 -c:a pcm_s16le -ar 44100 seg/$1.mov
    ffmpeg -i seg/$1.mov -an -c:v mjpeg -q:v 2 -pix_fmt yuvj420p seg/$1.avi; done
    python3 reel.py seg output/conto_i_miei_sbagli_reel.mp4

Allineamento prove -> pezzo finito (secondi del blocco D): A-8.56 · B(8-14)-4.13 · B(30-35)-25.04 · C(0-2.5)+9.23. Battito 120 bpm.
Da non usare in audio: blocco A a 0-8 s e da 19 s (bestemmie).
