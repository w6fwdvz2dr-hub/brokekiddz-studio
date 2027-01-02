# Scaletta minima del narratore: cambia percorsi, secondi e nomi. Campi spiegati qui sotto.
S = '/percorso/lavoro/'
VIDEO = S + 'montaggio.mp4'            # montaggio approvato, 60 fps
LIVE = S + 'live.mp4'                  # serve solo per le clip extra
OUT = S + 'video_narratore.mp4'; LAV = S + 'nar'
AREA = (1728, 972)                     # larghezza e altezza dell'immagine, in alto a sinistra (il resto e' cornice)
CORNICE = S + 'cornice.png'            # png trasparente da mettere sopra le clip extra, o None
VOCI = {1: S + 'narratore.mp3'}        # file della voce fuori campo
MUSICHE = {'A': (S + 'base.wav', 24.0, 12.0, 4)}   # file, secondo d'inizio, durata del giro, ripetizioni da mediare
                                       # ripetizioni 1 = tratto unico, anche dalla libreria libera: 'T': ('cc0:tension-22s', 2, 18, 1)
TRASCRIZIONE = S + 'chi_parla.json'    # uscita di chi_parla.py
CAPITOLI = [30.1, 146.85, 305.4]       # secondi del montaggio in cui compare ogni cartello
MUTO = [(0, 30)]                       # tratti senza musica (canzoni, registrazioni)
# voce della live da sistemare: 'mobile' schiarisce e livella, 'fissa' livella soltanto. Fuori le canzoni
PULISCI = [(30.3, 144.9, 'fissa'), (305.2, 983.9, 'mobile')]
# il narratore parla sopra le scene che scorrono, senza fermo: apertura, pausa lunga di scene vere, ripresa
SOPRA = [dict(t=1.2, v=1, p=[(0, 1.45, 'n')], r=[(.3, 1.4)], e=[(1.3, 'boom')], m='A', musica=(0, 10.9)),
         dict(t=21.9, v=1, p=[(4.0, 11.76, 'n')], r=[(10.7, 11.7)], e=[(10.7, 'boom')], m='A', musica=(21.2, 30.1))]
# t secondo del montaggio dove si ferma · p pezzi di voce (da, a, modo): s spettatori, d a chi e' in video, n annuncio
# a a chi parla · canta chi sta per attaccare · z zoom (secondo voce, centro, scala) · e effetti (secondo voce, nome)
# r parole col riverbero · m musica · rip (da, a, centro, scala) fa ripartire una frase vera · clip [(secondo live, durata, (w, h, x, y))]
EVENTI = [
    dict(t=84.85, v=1, p=[(4.7, 9.0, 's')], z=[(7.2, (800, 400), 1.35)], e=[(7.2, 'ding')], r=[], m='A'),
    dict(t=84.85, rip=(82.5, 84.75, (800, 400), 1.75)),
    dict(t=84.85, v=1, a='dearwave', p=[(9.6, 13.2, 'd')], z=[(11.8, (800, 400), 2.3)], e=[(9.6, 'boom'), (13.0, 'cassa')], r=[(12.0, 12.9)], m='A'),
    dict(t=203.15, v=1, canta='DEBBO', p=[(13.3, 16.5, 'n')], z=[(13.9, (1360, 660), 2.3)], e=[(15.5, 'boom')], r=[(15.7, 16.4)], m='A'),
]
PROVA = (60, 150)                      # tratto continuo del montaggio (da, a) per la prova
