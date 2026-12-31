# LEXOTAN (videoclip)
- `testo_video.py`: testo della canzone sul video (Python con Pillow, ffmpeg). `testo_prova.json`: tempi e posizioni da 0:11 a 0:24.
- `lampi_correzione.py`, `lampi_master.py`: tolgono le macchie nel cielo create dall'export CapCut (2 fotogrammi ogni 4,8 s a 25 fps). Copia degli script usati: servono `dl/master.mov` e `mv.npy` (misure del colore per fotogramma) nella cartella di lavoro.
- I video non sono nel repo, sono stati mandati in chat.
- Da fare: versi dei primi 10 secondi da confermare, poi il testo su tutto il video (versione YouTube).

## Scritte dietro le persone (prova 0:51-0:57)
1. `sagoma.py da a`: ritaglia le persone (modello RobustVideoMatting rvm_resnet50 in ONNX, da GitHub).
2. `testo3d.js` + `render3d.cjs`: lettere animate in three.js, parole e tempi in `cues3d.json`. Con `PIATTO=1` lettere piatte, senza sono 3D piene. In TTFLoader va puntato l'import a `opentype.js` 1.3.4 locale, poi bundle con esbuild.
3. `componi3d.py`: mette le lettere tra sfondo e persone.
- Testo corretto da dearwave: «al mese me ce sbronzo».

## Video intero col testo (YouTube)
1. `mappa.py`: parole, tempi e posizioni di tutto il pezzo. Genera `cues3d_dietro.json`, `cues3d_davanti.json`, `testo_2d.json`.
2. `render3d.cjs` sui due file 3D, `sagoma.py` sugli stessi intervalli.
3. `monta.sh`: monta in 4 parti in parallelo (`video_completo.py`) e rimette l'audio originale.
- In 3D le frasi scelte dall'artista. Primi 10 secondi senza testo: versi da confermare.
- Versione scelta: testo solo sulle frasi 3D, resto pulito. `TESTO=testo_vuoto.json ./monta.sh ...` (senza `TESTO` mette anche il testo normale).
- Versione finale su Drive (31.12): un fotogramma più avanti della prima, lampi a 120k e 120k+2. `SRC=finale.mov DST=... PASSO=2 python lampi_master.py`; `SPOSTA` in `mappa.py`; sagome con `VIDEO=` e `MT=`.
