---
name: narratore-live
description: Aggiunge a un video tratto da una live la voce fuori campo ironica stile DMAX, con copione scritto sulla trascrizione, riconoscimento di chi parla, fermi immagine, botta e risposta, musica, effetti e scontrini. Usala quando Daniele chiede narratore, voce fuori campo, doppiaggio, vlog YouTube dalla live, o "chi sta parlando" in una registrazione.
---

# Il narratore dei video broke kiddz

Nasce dal primo video lungo (gennaio 2027). Ogni regola è costata una versione rifatta.
Per tagli, sync e testi delle canzoni vale la skill `monta-live`: questa viene dopo, sul montaggio approvato.

## La regola che regge tutto
**Il copione del narratore parla con la trascrizione.** Mai scrivere le battute prima di sapere chi dice cosa e a che secondo.
Ogni battuta ha tre cose scritte accanto: **la frase vera che la precede, chi l'ha detta, la frase che la segue.** Se una manca, la battuta non si scrive.

## Si lavora a sondaggi
Daniele non deve spiegare il metodo: **lo guida questa skill.** Ogni decisione si chiede con il sondaggio (`AskUserQuestion`), mai con una domanda in fondo a un messaggio lungo.
- Il materiale da giudicare (testo, fotogrammi, prova) si manda **prima** in chat; il sondaggio ripete in breve di cosa parla.
- Opzioni corte e concrete, la consigliata per prima. Massimo 4 domande per volta. "Altro" c'è già da solo.
- Mentre lui risponde, avanti con quello che non dipende dalla risposta.

## I passi
| # | Cosa fa Claude | Sondaggio |
|---|---|---|
| 0 | Dice i passi in tre righe e parte | Durata? Chi viene preso in giro? Quali basi? Cosa va tolto? |
| 1 | Trascrive e divide le voci con `scripts/chi_parla.py` | **"Chi è questo?"**: un fotogramma e una frase per ogni voce senza nome. Mai tirare a indovinare |
| 2 | Scrive il copione sopra la trascrizione (battuta + frase prima + chi la dice + frase dopo) | Copione: va bene / più cattivo / più corto / cambio queste battute |
| 3 | Dà il testo pronto da incollare su ElevenLabs, in un blocco solo | Voce: genera lui e manda l'mp3 / quale voce usare |
| 4 | Trascrive l'mp3 parola per parola, compila la scaletta (`esempio_narratore.py`), lancia `scripts/copione.py` finché ogni avviso è risolto o guardato | nessuno |
| 5 | `scripts/narratore.py scaletta.py --prova`: **un tratto continuo** di 1-2 minuti, mai pezzetti incollati (sembrano tagli sbagliati e si sente solo il narratore) | Musica alta/giusta/bassa · si sentono bene loro? · frasi da togliere |
| 6 | `scripts/narratore.py scaletta.py`, controlli, consegna | Pubblico così / cambio questi minuti |

Mai il video intero prima dell'ok al passo 5.

**ElevenLabs:** piano gratis, solo uso non commerciale: credito "voce: elevenlabs.io" e monetizzazione spenta. Nel testo `[pause]`, `[long pause]`, `[whispers]`, `[annoyed]`; i nomi letti male si scrivono come si pronunciano.

## Quanto parla
**Serve a staccare una cosa dall'altra, non a commentare.** Nella Porchetta da 23 interventi (2:20) siamo scesi a 10 stacchi (1:27 su 18:50), e solo allora andava bene.
- Sotto l'8% del video, almeno 45 secondi tra uno stacco e l'altro. `copione.py` lo controlla da solo.
- **Cambio di capitolo: la voce parla SUL cartello.** Il cartello entra, resta fermo finche' la frase e' finita, si strappa e parte subito la scena: dice "si magna" e si mangia. Il fermo va sul cartello gia' posato (circa 1,5 s dopo che e' entrato), senza altri annunci prima: nell'evento metti `cartello=1`, che toglie zoom e lampo. Per chi entra a meta' capitolo il fermo va sul suo primo fotogramma, prima che apra bocca. I tagli esatti si cercano fotogramma per fotogramma, e i cartelli si scrivono in `CAPITOLI` così `copione.py` controlla.
- Posti giusti: cambio di scena, arriva uno nuovo, comincia una storia nuova, parte il pezzo. In più al massimo due gag col botta e risposta.
- Via tutto quello che spiega ciò che si vede già.
- **Apertura:** "In questo video…", poi **una ventina di secondi di scene vere** con il loro audio e la musica sotto, poi riparla una volta sola e stacca sul primo capitolo (campo `SOPRA`). **La seconda parte dà il contesto:** che giorno è, dove siamo, chi sono, cosa vogliono e cosa va storto. Chi non li conosce deve capire il video da lì. Mai tutta la presentazione di fila.
- **Chiusura:** "Nelle prossime puntate di Scontrini… la porta!"

## Regole del copione
- **È un telecronista che presenta quello che succede**, non un professore che commenta. "Ecco Skunk… che registra!" e poi si vede Skunk.
- **Due registri:** agli spettatori (vicino, quasi sussurrato) e a chi sta in video (più forte, con l'eco "dal soffitto", zoom sulla faccia).
- **Prende in giro dearwave**, non gli altri, se non lo chiede lui.
- **Se parla a qualcuno, quella persona ha appena parlato** ed è in campo. Rispondere a dearwave mentre parla un altro è l'errore più grave.
- **Botta e risposta:** frase vera → narratore "ma che ha detto?" → **riparte la frase vera con lo zoom** → narratore. È il taglio che gli piace di più (campo `rip`).
- **Chi canta si presenta prima che attacchi**, non a strofa iniziata.
- **Mai interrompere a metà frase:** il fermo cade in una pausa tra due frasi.
- Un tormentone torna alla fine. Una gag con i numeri sale (0%, 3%, 10%) e poi crolla.

## Immagine e suono
- Nelle live si parla sempre: il narratore **blocca l'immagine**, non si sovrappone. Zoom secco sulla battuta. In alternativa clip extra della serata (`clip`).
- **Sotto il narratore c'è sempre musica**, anche in apertura e in chiusura: sale nelle sue pause, scende quando parla, muta quando parlano loro.
- **Apertura con la base del pezzo che dà il titolo al video**, che torna più delle altre. Poi le altre basi loro (chiedere il file o cercarlo sul Drive), tensione o orchestra dove serve, ambient sulle facce perse: libreria CC0 di `editing-videos`, campo `('cc0:tension-22s', 2, 18, 1)`.
- Base ricavata da un pezzo finito: `audio-separator … -m UVR-MDX-NET-Voc_FT.onnx`, poi un giro intero di battute (campo `musiche`). Cercare il tratto dove la voce è già assente (finale, intro).
- Effetti: colpo basso sulla battuta, cassa sui soldi, campanello sulle facce perse, riverbero solo sulle parole finali.

## Volumi
- **Loro si devono sentire quanto il narratore:** lui sta al massimo 1-2 dB sopra. Gli script livellano tutti e due; si misura, non si va a occhio.
- Musica a −23 dB nelle pause e **−33 sotto la voce**, cioè 20 dB sotto (`MUSICA_DB`). Con −12/−18 e con −17/−26 ha detto due volte che era troppo alta.
- **La camera mobile è ovattata:** tratti in `PULISCI` come `'mobile'` (schiarisce e livella). Il microfono fisso come `'fissa'`. Le canzoni restano fuori. Se il telefono ha tagliato del tutto una parola, non si recupera: dirlo.
- Se cambiano solo suoni e volumi: `--solo-audio`, le immagini non si rifanno.

## Sottotitoli
- **Il dialetto stretto non si sottotitola:** Whisper inventa. Solo le frasi che detta lui, scritte come le dice lui.
- I nomi di persone che non conosciamo non si scrivono e non si inventano.

## Chi parla: quanto fidarsi
- Servono 10-20 s puliti per persona, **parlato per il parlato e canto per il canto**: con l'autotune la stessa persona sembra un'altra.
- Lo script prova da solo i campioni e stampa quanti ne riconosce. Sotto l'80% per una persona, cambiare i campioni.
- Con più voci insieme o un campione corto è un indizio, non una prova: guardare il fotogramma (labbra, microfono). Se resta il dubbio, si chiede a lui.

## Prima di consegnare
Se il copione è ancora in discussione, non esportare il video intero. Consegna: copia leggera da telefono più qualità piena in zip a parti da 380 MB (limite della chat 400), con capitoli e crediti pronti da incollare.
Fotogramma di ogni fermo guardato · durata audio = durata video · volume tra −16 e −13 LUFS, picco sotto −1 dB · le battute ritrascritte dal file finale · livello di loro prima e dopo ogni fermo vicino a quello del narratore · capitoli ricalcolati · quello che non si può sentire (bestemmie, recitazione) detto chiaro a lui.
**Il repository è pubblico:** testi, copioni, audio e video della live non ci vanno mai.

## Targhette coi nomi
- Ogni persona ha la targhetta **alla prima inquadratura in cui si riconosce**, non quando comincia a cantare.
- Se il narratore la presenta, la targhetta esce **mentre dice il nome**, dentro il fermo immagine, e continua quando il video riparte.
- Prima di esportare guarda un fotogramma all'ingresso di ognuno: se la targhetta arriva dopo, e' sbagliata. Togli quelle vecchie in ritardo, mai due per la stessa entrata.
- Ogni capitolo ha il suo annuncio sopra il cartello. Se nelle voci registrate ne manca uno, chiedi quella frase insieme alle altre, in un blocco solo.

## Voce e immagine combaciano (controllo obbligatorio)
- Quando il narratore nomina una persona o una cosa, **si vede quella** in quel momento. Vale anche per le clip sopra cui parla e per l'apertura: una immagine per ogni frase.
- Un richiamo ("ve lo ricordate?") sta **subito prima** del flashback o della frase che richiama, mai dopo la gag.
- "Ultima storia", "tocca a...": al primo fotogramma della scena nuova, non a scena iniziata.
- Le scritte che ripetono una sua battuta escono **dopo** che l'ha detta.
- Prima di consegnare fai una tavola con quattro fotogrammi per ogni intervento (prima, inizio, battuta, dopo) e confrontala col copione.
