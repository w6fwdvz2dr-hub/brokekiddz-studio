# B★ cromato 3D — loop 9:16, 6 s, senza audio

- `traccia.py` ricava i contorni vettoriali da `brand/loghi/BK_B-stella_nero.png` → `shapes.json`
- `scena.html` scena three.js (r187): B★ estruso in cromo #B8B8B2 su nero #0E0E0E, luci crema #F3EFE6.
  Logo sempre frontale: **nessuna rotazione nel piano** (regola della Bibbia), solo oscillazione prospettica e riflessi che scorrono.
- `render.js` esporta i fotogrammi con Chromium (serve `npm i three` accanto a `index.html` e un `python3 -m http.server 8765`).
- `output/bk_cromo_9x16_6s.mp4` 1080×1920, 30 fps, grana, loop perfetto (adatto a Canvas Spotify / intro reel).
