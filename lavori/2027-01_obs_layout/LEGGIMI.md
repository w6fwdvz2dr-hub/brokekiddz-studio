# Layout animati OBS · SCONTRINO
Pagine per la fonte **Browser** di OBS, 1920x1080, trasparenti e senza internet: font e loghi sono dentro il file. L'orologio è quello del PC.

In ogni scena: **+ → Browser → File locale**, scegli l'`.html`, larghezza **1920**, altezza **1080**, e spunta «Aggiorna il browser quando la scena diventa attiva». Il layout va **sopra** alle camere nell'elenco delle fonti.

Posizione delle camere: selezionala, **Ctrl+E**, allineamento in alto a sinistra, tipo di riquadro «Adatta all'esterno» (Scale to outer bounds), con il ritaglio se OBS lo propone.

| Layout | Camera: posizione · dimensione | Zaza cam: posizione · dimensione | Ordine, dall'alto |
|---|---|---|---|
| `1_camera_con_zaza_cam` | 0, 0 · 1728x972 | 0, 710 · 463x262 | layout, zaza cam, camera |
| `2_zaza_cam_grande` | 1380, 754 · 480x270 | 0, 0 · 1920x1080 | layout, camera, zaza cam |
| `3_due_camere` | 40, 210 · 900x506 | 980, 210 · 900x506 | layout, poi le due camere |
| `4_solo_zaza_cam_riquadro` | 0, 0 · 1920x1080 | 0, 790 · 516x290 | layout, zaza cam, camera |
| `5_solo_zaza_cam_intera` | nessuna | 0, 0 · 1920x1080 | layout, zaza cam |
| `6_studio_camera_e_FL` | come nella scena: 0, 0 · 768x1080 | FL: 768, 0 · 1152x1080 | layout sopra a tutto |
| `7_schermo_intero_camera_piccola` | come nella scena: 1259, 462 · 661x618 | schermo: 0, 0 · 1920x1080 | layout sopra a tutto |
| `8_fullcamera` | 0, 0 · 1920x1080 | nessuna | layout, camera |

## Personaggio
`personaggio_ogni_10_minuti.html`: fonte Browser 1920x1080, sopra a tutto. Ogni 8-12 minuti compare per 10 secondi una animazione a caso: lecca-lecca con fumo, oppure bandiera BK.
- **Togli** le spunte «Aggiorna il browser quando la scena diventa attiva» e «Arresta la fonte quando non visibile», altrimenti il conto riparte.
- Creala una volta e nelle altre scene aggiungila con «Aggiungi esistente»: il conto resta uno solo.
- Per provarla: tasto destro, **Interagisci**, e clicca. Ogni clic alterna le due animazioni.
- Il tempo si cambia in testa allo script: `MINUTI` e `SCARTO`. Disegni: `anima_stella.py lecca|bandiera`.

`fai_layout.py` li rigenera: testi del nastro in `NASTRO`.
