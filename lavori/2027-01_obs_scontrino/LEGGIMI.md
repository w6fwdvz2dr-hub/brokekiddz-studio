# Transizioni OBS · SCONTRINO
Video WebM trasparenti, 1920x1080 a 60 fps, con i suoni del pacchetto YouTube. **Punto di transizione: 600 ms per tutte.**

| File | Quando | Durata |
|---|---|---|
| `1_cambio_scena.webm` | ogni cambio camera o scena | 1,4 s |
| `2_si_parte.webm` | verso la prima scena della live | 1,9 s |
| `3_pausa.webm` | verso la scena di pausa | 1,9 s |
| `4_fine.webm` | verso la scena offline | 1,9 s |

## In OBS
1. Riquadro Transizioni scena (Scene Transitions) → **+** → **Stinger**, e dagli un nome.
2. File video: il `.webm`. Tipo del punto di transizione: **Tempo (Time)**. Punto: **600 ms**.
3. Ripeti per gli altri file e lascia selezionata `1_cambio_scena`: è quella di base.
4. Tasto destro sulla scena di pausa → transizione dedicata (Transition Override) → la tua «pausa». Lo stesso per inizio e offline.

`fai_transizioni.py` le rigenera: testi e tempi sono in `TUTTE`.
