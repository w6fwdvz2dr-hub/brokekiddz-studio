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
| 5 | `scripts/narratore.py scaletta.py --prova`, 1-2 minuti | Musica alta/giusta/bassa · frasi da togliere · ritmo dei tagli |
| 6 | `scripts/narratore.py scaletta.py`, controlli, consegna | Pubblico così / cambio questi minuti |

Mai il video intero prima dell'ok al passo 5.

**ElevenLabs:** piano gratis, solo uso non commerciale: credito "voce: elevenlabs.io" e monetizzazione spenta. Nel testo `[pause]`, `[long pause]`, `[whispers]`, `[annoyed]`; i nomi letti male si scrivono come si pronunciano.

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
- **Musica sotto il narratore e tra una frase e l'altra, muta quando parlano loro.** Cambiare base ogni tanto: le basi dei loro pezzi, chiedendo il file o cercandolo sul Drive.
- Base ricavata da un pezzo finito: `audio-separator … -m UVR-MDX-NET-Voc_FT.onnx`, poi un giro intero di battute (campo `musiche`). Cercare il tratto dove la voce è già assente (finale, intro).
- Effetti: colpo basso sulla battuta, cassa sui soldi, campanello sulle facce perse, riverbero solo sulle parole finali.

## Sottotitoli
- **Il dialetto stretto non si sottotitola:** Whisper inventa. Solo le frasi che detta lui, scritte come le dice lui.
- I nomi di persone che non conosciamo non si scrivono e non si inventano.

## Chi parla: quanto fidarsi
- Servono 10-20 s puliti per persona, **parlato per il parlato e canto per il canto**: con l'autotune la stessa persona sembra un'altra.
- Lo script prova da solo i campioni e stampa quanti ne riconosce. Sotto l'80% per una persona, cambiare i campioni.
- Con più voci insieme o un campione corto è un indizio, non una prova: guardare il fotogramma (labbra, microfono). Se resta il dubbio, si chiede a lui.

## Prima di consegnare
Fotogramma di ogni fermo guardato · durata audio = durata video · volume tra −16 e −13 LUFS, picco sotto −1 dB · le battute ritrascritte dal file finale · capitoli ricalcolati · quello che non si può sentire (bestemmie, recitazione) detto chiaro a lui.
**Il repository è pubblico:** testi, copioni, audio e video della live non ci vanno mai.
