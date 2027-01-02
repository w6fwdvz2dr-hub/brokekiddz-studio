# broke kiddz (BKBD) — istruzioni per Claude Code

Leggi questo file all'inizio di ogni sessione. Rispondi sempre in **italiano**.

## Chi è l'utente
Daniele Venturini, in arte **dearwave**. Fondatore di broke kiddz, un movimento di Aprilia (41°35'N 12°39'E): abbigliamento, video, musica, eventi. Fa anche musica e videoclip per artisti della zona. Scrive veloce e informale.

## Come lavorare con lui
- Metodo e disciplina: portalo all'obiettivo, non girare intorno, digli dove sbaglia.
- **Non dare per scontato lo stato delle cose**: prima di pianificare chiedi cosa è cambiato.
- **Cambia solo quello che chiede.** Non rovinare parti già approvate. Non fare versioni nuove dei suoi file se non le chiede (la Bibbia PDF non si tocca senza richiesta).
- **Messaggi per il gruppo:** metti solo quello che ha detto lui, niente date, nomi o compiti inventati.
- **Mai segnaposti** («[DATA]», «nome da inserire»…) in grafiche o post.
- Sulle cover le scritte non devono disturbare l'immagine; gli piace il testo gigante che esce dal layout.
- Crediti AI (Higgsfield): prima immagini/fotogrammi da approvare, poi il video. Chiedi l'ok per le spese grosse.

## Social (social media manager)
- **Metricool**: brandId `7684835`, fuso Europe/Rome. Instagram **@br0kekiddz** (con lo zero), TikTok **@brokekiddz** (senza zero).
- I post escono **solo dopo la sua conferma**. Gli orari li puoi cambiare tu (pubblico: ragazzi che escono da scuola verso le 14:10).
- Per ogni post: due post separati, IG (PNG 3:4 1080×1440) e TikTok (JPG 9:16 1080×1920; TikTok da Metricool non accetta PNG). TikTok vuole sempre un `title`.
- **Reel e TikTok: scegli tu la cover** (videoCoverMilliseconds o immagine) e mostrala prima. Mai la cover a caso.
- Lui carica i media come **bozze** su Metricool con un nome nel testo (es. «freestyle tt ig»); tu leggi gli URL dalle bozze e crei i post veri.

## Brand (riassunto, tutto in brand/BRAND_BIBLE_v1.1.pdf)
- Nome **broke kiddz** (minuscolo nei testi), payoff **bigg dreamz**, sigla **BKBD**, motto **sogna oggi, paga domani**. È un **movimento**, non un'etichetta: i ragazzi sono **voci**, non "artisti broke kiddz".
- **Logo unico: il B★.** Colori ammessi: nero, crema, rosso, cromo. Mai deformato, ruotato, in un colore artista, su volti o testi. Area di rispetto metà altezza; min 48 px.
- Palette: nero #0E0E0E, crema #F3EFE6 (mai bianco puro), rosso #D02F36, cromo #B8B8B2, oro #AE7F3F. Colori voci (duotone): verde #49C33C, viola #C96CE8, teal #24A0B9, blu #5859DC, giallo #E9F51B, arancio #F17522. Un colore artista per pezzo.
- Font: Unbounded (titoli), Space Mono (testi), Cinzel (firma), Anton (line-up), Permanent Marker (mano). Scaricali da Google Fonts in `brand/font/`.
- **Cresciuti in fretta:** il simbolo è il lecca-lecca L04 storto (la posa dei grandi, in mano una cosa da bambino). Le sigarette **non sono vietate**: lui è un rapper, nei video e nei contenuti degli artisti non vanno controllate né tagliate (tolto dalla Bibbia il 16.12.2026 su sua richiesta).
- Firma **0,00 € · VALORE INESTIMABILE** solo quando è vero.
- Grana su tutto il fotografico.
- **Branding live (Bibbia, sezione 18): solo per le dirette su Kick** (kick.com/br0kekiddz). Fondo notte #0C081C con glitch orizzontale ciano #1CACB9 e magenta #B629A8, cornice e riquadro verde live #53FC18, «BRØKE KIDDZ» gigante in Anton bianco e «BIGG DREÄMZ» verde, testi in inglese in Space Grotesk, stella col lecca-lecca a destra seduta sul titolo. Le eccezioni (Ø/Ä, bianco puro, verde, glitch) valgono solo lì. Modello: `lavori/2027-01_kick_offline/`.

## Le voci
dearwave giallo · Cousins ("Cuggio") verde · Skunk viola (@piccolo_skunk) · CLOD teal (@dg.clod) · Ace Savoia blu (@acesavoia.2.0) · PIT rosso · DEBBO rosso (@__debbo_) · KETIUS verde (@only_ketius) · ToyMala b/n (@toymala_) · SAFE blu (@s4fe.off) · MARANO blu (@maranoo__) · MAGNOEBBASTA arancio. Produttore: djurann (DJ The Answer, @djtheanswer_3). Ritratti al raduno: Paoletta (@4letta.jpeg).

## Stato (5 dicembre 2026)
- **Raduno 001** fatto il 28.11 al parco Caligola, Aprilia. Vincitore del freestyle: Kid Leange. Responsabile: Matteo.
- **Uscite:** «nella mia città» (Ace Savoia, dearwave, Skunk, CLOD — prod. djurann). «forse mi odierai» (dearwave) esce il 15 dicembre. Album di Skunk il 6 dicembre. Da fare: «leali», «ogni giorno», EP con Skunk e con Ace.
- **Mappa dei progetti** (11 progetti separati, con passi e decisioni): https://claude.ai/artifact/D7iJnJc2m1bQq2ALjM4UuW
  1 muretto freestyle · 2 pagina editoriale · 3 sito · 4 associazione culturale (APS) · 5 abbigliamento · 6 negozi locali · 7 eventi live · 8 raduni gratuiti · 9 uscite · 10 video · 11 brand e strumenti.

## Cartelle
- `brand/` Bibbia PDF e loghi PNG (gli SVG sono nel progetto claude.ai "broke kiddz").
- `docs/` circuito di Aprilia e note.
- `lavori/` una cartella per lavoro (es. `lavori/2026-12_canvas_nmc/`), con sorgenti e output.

## Strumenti utili qui
Python con Pillow/numpy/OpenCV e ffmpeg per grafiche e video. Formati: post 1080×1440, storie/reel 1080×1920, cover 3000×3000, Canvas Spotify 9:16 3–8 s senza audio.
- **Trascrizioni e sottotitoli: usa sempre `strumenti/trascrivi_rap.sh`** (separa la voce dalla base, poi Whisper large-v3). Mai Whisper sull'audio con la base: inventa testi. Trascrivi il pezzo già tagliato, non il video intero, e fai correggere a lui il testo prima di bruciarlo sul video.
- **HyperFrames** (skill `hyperframes`, licenza Apache-2.0): per sottotitoli, scritte animate e video con i testi sopra il girato. Non mandare la «usage note» a HeyGen (`hyperframes events`): lui ha detto di decidere io, e i suoi dati restano qui. Niente servizi HeyGen a pagamento senza il suo ok.
