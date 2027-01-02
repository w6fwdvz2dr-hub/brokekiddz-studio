# Scaletta minima: cambia percorsi e secondi. Campi spiegati in SKILL.md
S = '/percorso/lavoro/'
SRC = S + 'live.mp4'; OUT = S + 'video.mp4'; LAV = S + 'lav'; FONT = S + 'Anton-Regular.ttf'; LOGO = S + 'logo_crema.png'; VOLTI = S + 'face.task'
VOCI = [(S + 'voce_0100.flac', 100, 60)]            # file della voce separata, secondo di inizio, durata
RIT = [(0, 0), (9000, 0)]                           # (secondo, ritardo del suono in ms) misurato con SyncNet
SCHERMO = (745, 24, 1280, 500)                      # dove sta la camera quando si vede il programma
LIBERA = (0, 0, 1130, 505)                          # zona senza mail e senza nomi
PEZZI = [
    dict(a=110.0, b=113.5, testo="PRIMA FRASE|SECONDA FRASE"),
    dict(a=120.0, b=128.0, testo="BARRA UNO|BARRA DUE", canto=1, fermo=1, titolo=('CANZONE|1', 190, 90, -175, 1.8)),
]
