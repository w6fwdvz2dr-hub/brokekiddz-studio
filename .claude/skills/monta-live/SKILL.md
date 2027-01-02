---
name: monta-live
description: Monta reel e video YouTube da una live o da una sessione in studio di broke kiddz (parlato + canzoni registrate sopra una base). Usala ogni volta che c'è una registrazione lunga da tagliare, un audio fuori sync, sottotitoli su rap o parlato romano, o quando le parole escono tagliate.
---

# Montare una live broke kiddz

Nasce dagli errori fatti sulla prima live (dicembre 2026). Ogni regola qui sotto è costata una versione buttata.

## Regole
1. **I tempi di Whisper non decidono mai un taglio.** Whisper fa partire le parole fino a 1 s prima e le chiude 0,1-0,4 s prima. I tempi veri li dà `voce.allinea()` col testo giusto; la fine vera `voce.fine_parola()`.
2. **La parola finisce, sempre.** Se il beat obbliga a tagliare prima, la coda della voce continua sopra il pezzo dopo (`coda`).
3. **Testo:** due trascrittori diversi (parakeet-tdt-0.6b-v3 per il parlato, Whisper large-v3 per il canto) sulla voce separata. Dove non sono d'accordo si confrontano le frasi con `voce.punteggio()`. I dubbi rimasti vanno elencati a Daniele. Se una frase non si capisce, si taglia il pezzo.
4. **Il sync si misura, non si immagina.** SyncNet sulla voce separata, in più punti: il ritardo cambia lungo la live. Correzione: per il suono al tempo t si prende l'immagine a t − ritardo.
5. **Canzone finita:** sotto ogni barra va la ripresa in cui è stata registrata davvero, trovata per correlazione tra le voci separate. Dove non si trova, si mostra chi ascolta, non labbra a caso.
6. **Fuori dall'inquadratura:** mail, nomi di chi entra, schermo del programma.
7. **Suoni ed effetti pochi**, uno per artista al massimo. Niente fermi in bianco e nero.
8. **Prima di mandare un file:** voce presente dall'inizio alla fine (separala di nuovo dal file finale e riallinea i testi), volume −14 LUFS, foglio di fotogrammi guardato, sync misurato sul file finale.

9. **Tagli puliti nei due sensi:** ritrascrivi ogni pezzo del file finale. Deve esserci l'ultima parola intera e non l'inizio di quella dopo.

## Come si fa
1. Voci: `audio-separator in/*.wav -m UVR-MDX-NET-Voc_FT.onnx --single_stem Vocals`, un file per pezzo, col secondo di inizio nel nome.
2. Testi: `onnx_asr.load_model('nemo-parakeet-tdt-0.6b-v3', cartella_locale)`, blocchi da 14 s. La cartella deve contenere file veri, non i link della cache di Hugging Face.
3. Scaletta in Python (esempio: `esempio_scaletta.py`), poi `python3 scripts/monta.py scaletta.py --solo-audio` per controllare tempi e testi in un minuto, poi senza opzione per il video.

### Campi di un pezzo
`a`, `b` secondi della live · `testo` frasi separate da `|` · `fermo` non spostare i tagli (pezzi a tempo) · `canto` tiene la base piena · `base` volume della base sotto il parlato (0,35) · `coda` secondo in cui finisce la parola tagliata · `pulisci` toglie l'avanzo della parola prima · `dopo` secondi in più (risate) · `area` (x0,y0,x1,y1) pulita · `riprese` [(tempo, spostamento, {opzioni})] · `titolo` (testo|rosso, corpo, x, y, durata).

I modelli (separatore, allineatore, volti, SyncNet) non stanno nel repo: si scaricano a ogni sessione nuova.
