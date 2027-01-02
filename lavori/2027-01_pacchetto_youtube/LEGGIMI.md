# Pacchetto YouTube · SCONTRINO

Grafica, suoni e montaggio per i video tratti dalla live di Capodanno: **LA PORTA** e **LA PORCHETTA**.
La live (e ogni suo fotogramma) **non va mai nel repository**: tienila fuori, così come la cartella di lavoro e i video finiti.

## Uso
```
pip install pillow numpy opencv-python-headless playwright     # più ffmpeg e Chromium
python3 applica.py la_porta.json LIVE.mp4 /cartella/lavoro USCITA.mp4 --piano   # 1 minuto: tempi, avvisi e audio, senza video
python3 applica.py la_porta.json LIVE.mp4 /cartella/lavoro USCITA.mp4           # video 1920x1080 a 60 fps
```
Se si interrompe, rilancia lo stesso comando: i segmenti già fatti non si rifanno.

## Scaletta (.json)
Tutti i tempi sono quelli **della live** (secondi o `h:mm:ss.d`); lo script li sposta da solo dopo apertura e zaza cam.

| Voce | Cosa fa |
|---|---|
| `tagli` | `[inizio, fine]`, montati nell'ordine scritto, anche fuori cronologia |
| `foto` | fotogrammi per la stampa a puntini: `nome` → tempo; si usano come `nome_r` |
| `apertura` | `foto`, e se serve `su` e `largo` in px per inquadrarla |
| `capitoli` | `n`, `titolo`, `foto`, `a`; avvisa se due sono a meno di 90 s |
| `nomi` | `voce` (dearwave, Skunk, DEBBO) e `a`; gli altri colori si aggiungono in `VOCI`, `fermi.py` |
| `frasi` | `a`, `dura`, `testo`: `[["secondo me",0],["si è aperto",1]]`, 1 = parola forte in rosso |
| `zaza` | `da`, e `dura` (3,4 s se manca); a metà velocità, poi la live riparte da dove si era fermata |
| `chiusura` | `altro` video, `foto`, `dura` (YouTube vuole da 5 a 20 s) |
| `ora_inizio` | ora vera d'inizio live in secondi (67507 = 18:45:07), per l'orologio della zaza cam |
| `volume_db`, `maxrate` | volume della live e peso del file |
| `minicam` | facoltativo: `[[da, a]]` se il riconoscimento automatico sbaglia |

Se un tempo cade in due tagli (anticipo d'apertura) vale l'ultimo; con `"nel_taglio": 1` scegli tu.
Ciò che cade fuori dai tagli viene saltato con un avviso. Il telefono girato si riconosce da solo e i lati neri diventano carta.

## Tiri (orari controllati fotogramma per fotogramma)
1:53:27,0 · 1:55:19,0 (a 1:55:12 sta solo accendendo) · 1:55:51,9 · 1:58:31,3 · 1:59:18,7 · 2:00:17,6 · 2:07:57,6 · 2:11:31,6

## File
`fermi.py` disegno dei pezzi · `anima.py` animazioni · `applica.py` montaggio · `prepara.py` retino e sorveglianza ·
`suoni.py` suoni originali, sintetizzati da zero · `pezzi/` PNG trasparenti per altri programmi (`esporta.py` li rigenera).
`la_porchetta.json` è pronto come grafica: i tagli dentro sono solo di prova.

Su YouTube, nella schermata finale: il video va sul riquadro a sinistra, il tasto iscriviti sul cerchio tratteggiato.
