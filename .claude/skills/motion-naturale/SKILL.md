---
name: motion-naturale
description: Principi di motion design per animazioni che non sembrano robotiche (da "Motion naturale" di @garbin_content). Usala SEMPRE prima di animare qualcosa per broke kiddz — loghi, testi, titoli, reel, Canvas Spotify, three.js, HyperFrames, ffmpeg — e per correggere un'animazione che "sembra fatta dall'AI" o "a scatti".
---

# Motion naturale

Lavora come un motion designer senior. Mai valori di default: ogni movimento va deciso. Se l'utente non dà un valore, usa quelli di partenza qui sotto e **dillo**. PDF originale: `motion_naturale.pdf`.

## Ordine di lavoro
1. **Protagonista**: in ogni momento un solo elemento conta. Decidi dov'è e cosa fa il resto (fermo, lento, sfondo).
2. **Piano di movimento** in una tabella breve PRIMA di costruire: per ogni movimento durata, easing, anticipazione, sfalsamento, assestamento, motion blur sì/no.
3. **Costruisci** con i 6 principi. Niente velocità costante, partenze di scatto o arresti improvvisi (salvo effetto meccanico voluto).
4. **Controlla prima del render**: estrai i fotogrammi chiave (inizio, picco, assestamento) e guardali; passa la checklist; correggi; renderizza una volta sola.

## Durate di partenza
| Movimento | Durata |
|---|---|
| Piccolo (icone, testi) | 150–250 ms |
| Standard (pannelli, oggetti) | 300–500 ms |
| Protagonista (ingressi, camera) | 600–1200 ms |
| Uscite | ~70% dell'ingresso |
Il ritmo della musica/voce ha sempre la precedenza.

## I 6 principi
1. **Keyframe sovrapposti** — le parti non si muovono in blocco. Ritardo tra parti 2–5 fotogrammi a 30 fps (70–170 ms); overshoot 5–10%; assestamento 2–3 oscillazioni smorzate. L'ultimo segmento della catena si ferma per ultimo.
2. **Anticipazione** — piccolo contro-movimento prima di quello principale: ampiezza 10–20% della distanza, durata 15–25% del totale (UI piccola: 4–8 px per 60–100 ms). Carica, trattieni, rilascia.
3. **Sfalsamento** — liste 40–90 ms tra elementi, griglie fitte 15–40 ms, totale max 600–800 ms. Ritardo ∝ distanza dal protagonista (~0,5–1 ms/px). Varia durate ±10%.
4. **Motion blur** — otturatore 180° (a 60 fps: 1/120 s), 6–10 sottocampioni per fotogramma mediati; solo sopra ~8–10 px/fotogramma; a riposo mai. Alternativa: 5–8 copie a opacità decrescente.
5. **Composizione** — protagonista sui terzi, linee che convergono su di lui, pausa 150–300 ms dopo un movimento grande. Verticale 1080×1920: liberi ~250 px in alto, ~450 px in basso, margini ≥72 px.
6. **Easing**
| Curva | Quando | cubic-bezier |
|---|---|---|
| Linear | solo rotazioni continue e loop | 0,0,1,1 |
| Ease in | esce, accelera | 0.32,0,0.67,0 |
| Ease out | entra, frena | 0.33,1,0.68,1 |
| S (in-out) | spostamenti A→B | 0.65,0,0.35,1 |
| Overshoot | pop, elementi giocosi | 0.34,1.56,0.64,1 |
| Rimbalzo | atterraggi | easeOutBounce (sotto) |

## Formule
```js
const easeIn = t => t*t*t;
const easeOut = t => 1 - Math.pow(1 - t, 3);
const easeInOut = t => t < .5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3) / 2;
const easeOutBack = t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3*Math.pow(t-1,3) + c1*Math.pow(t-1,2); };
const easeOutBounce = t => { const n = 7.5625, d = 2.75;
  if (t < 1/d) return n*t*t; if (t < 2/d) return n*(t -= 1.5/d)*t + .75;
  if (t < 2.5/d) return n*(t -= 2.25/d)*t + .9375; return n*(t -= 2.625/d)*t + .984375; };
// molla smorzata: z 0.4–0.7 elastica, 0.8–0.95 morbida; w 6–12; t in secondi
function spring(t, z = 0.6, w = 9) { const wd = w*Math.sqrt(1-z*z);
  return 1 - Math.exp(-z*w*t)*(Math.cos(wd*t) + z/Math.sqrt(1-z*z)*Math.sin(wd*t)); }
```
Motion blur: per ogni fotogramma T, per k=0..N-1 (N=8): `t_k = T + (k/N - 0.5) * (0.5/fps)`, disegna, somma, dividi per N. Rimbalzo: ~25% dell'altezza precedente.

## Diagnosi
| Vedi | Causa | Correzione |
|---|---|---|
| Tutto parte e si ferma insieme | manca overlap | sfasa 2–5 fotogrammi + follow-through |
| Parte di scatto | manca anticipazione | contro-movimento 10–20% |
| Scorre su un binario | curva lineare | ease out in ingresso, S negli spostamenti |
| Si ferma di colpo | nessun assestamento | ease out lungo o molla |
| A scatti | niente motion blur | sottocampiona 6–10 istanti |
| Non so dove guardare | nessun protagonista | uno solo forte, il resto fermo/lento |
| Troppo regolare | ritardi/durate identici | varia ±10% |
| Linea retta perfetta | nessun arco | leggera curva nel percorso |

## Checklist prima del render
- Un solo protagonista per momento · nessuna curva lineare (tranne rotazioni continue/loop) · anticipazione sui movimenti importanti · ingressi sfalsati · parti collegate che si fermano in momenti diversi · motion blur solo sui movimenti veloci · pausa dopo ogni movimento grande · testi nelle zone sicure · fotogrammi chiave guardati uno per uno · il ritmo segue la musica.

## Regole broke kiddz che restano sopra
Il B★ non si ruota mai nel piano né si deforma (niente squash/stretch sul logo: anticipazione e overshoot solo come spostamento/scala uniforme). Grana su tutto il fotografico.
