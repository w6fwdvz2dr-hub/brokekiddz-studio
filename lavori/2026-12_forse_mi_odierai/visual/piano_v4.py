"""Piano v4: clip scelte barra per barra sul testo. (inizio, fine) in secondi del pezzo,
passo = battute per taglio, lista = secondi del vlog (inizio di ogni clip)."""
# intro senza voce: arrivo, Aprilia, la crew
PIANO = [
 (0.0, 9.03, 4, [1516, 1524, 204, 212]),
 (9.03, 22.8, 2, [1364, 1396, 2736, 66, 144, 1252, 2794, 1604, 1620]),
 # strofa 1
 (22.8, 26.6, 2, [340, 380]),                 # vita normale, un figlio
 (26.6, 28.5, 2, [3020]),                         # il destino è scritto (cielo, aereo)
 (28.5, 31.5, 2, [104, 122]),                     # vivo per la musica: studio
 (31.5, 34.5, 2, [3084]),                    # capirlo da bambino
 (34.5, 36.3, 2, [132]),                          # ora stronzata da fastidio
 (36.3, 38.6, 2, [126, 1374]),                    # ogni barra mia è uno stimolo
 (38.6, 40.9, 2, [1378]),                         # mi prendevo sempre a male
 (40.9, 42.4, 2, [2074]),                         # fidati dell'istinto
 (42.4, 43.7, 2, [130]),                          # ora faccio tutto
 (43.7, 45.4, 2, [1084]),                         # ti caccio il listino
 (45.4, 46.7, 2, [1204]),                         # mi trovi operativo
 (46.7, 49.0, 2, [572, 452]),                     # alle 3 del mattino
 (49.0, 51.9, 2, [142, 66]),                      # clod e reddo
 (51.9, 54.5, 2, [2660, 2668]),                   # ci cammino
 (54.5, 57.2, 2, [828, 3022]),                    # ringrazio il cielo
 (57.2, 59.5, 2, [484, 2504]),                    # il tipo che mi insultava
 (59.5, 60.8, 2, [1660]),                         # prendo e droppo sempre
 (60.8, 63.9, 2, [1196, 1220]),                   # il mio prodotto
 (63.9, 64.8, 2, [114]),                          # poi lo perfeziono
 (64.8, 69.1, 2, [1516, 2004, 2020]),             # non mi fermo alle tue regole
 (69.1, 72.05, 2, [2508, 2737]),                  # come me le ha fatte un uomo
 # ritornello 1
 (72.05, 76.26, 1, [1604, 1620, 1756, 2716, 2808, 1612]),           # un bacio prima che te ne vai
 (76.26, 82.34, 1, [1764, 1772, 2860, 2132, 1666, 2794, 1588, 2068]),  # come stai
 (82.34, 88.7, 1, [1676, 1588, 1748, 1752, 1868, 1844, 1636, 1700]),  # non è normale / funerale
 (88.7, 96.06, 1, [1668, 1374, 1620, 1780, 2796, 1796, 1612, 1740, 2262, 1724]),  # forse mi odierai
 # strofa 2
 (96.06, 97.3, 2, [580]),                         # le notti da solo
 (97.3, 98.7, 2, [1908]),                         # offline (telefono)
 (98.7, 99.4, 2, [700]),                          # mai sobrio
 (99.4, 102.4, 2, [2628, 2852]),                  # luce e girasoli
 (102.4, 105.9, 2, [436, 540]),                  # da piccolo sei il prossimo
 (105.9, 108.4, 2, [716, 796]),                   # è ridicolo (risate)
 (108.4, 111.8, 2, [2164, 2964]),                 # sul beat ci corro
 (111.8, 114.5, 2, [1244, 134]),                  # un disco con i dolori
 (114.5, 117.2, 2, [1124]),                   # non l'ho presa come un gioco
 (117.2, 121.4, 2, [2258, 1380]),            # ragazzino con la testa a posto
 (121.4, 124.2, 2, [1252, 940]),                  # fuori posto
 (124.2, 126.2, 2, [1672]),                       # spingo sempre
 (126.2, 127.5, 2, [2836]),                       # la mattina lavoro
 (127.5, 129.4, 2, [1260]),                       # la sera creo il mio mondo
 (129.4, 131.7, 2, [108]),                        # al mio posto
 (131.7, 133.2, 2, [1210]),                       # un'altra hit
 (133.2, 134.5, 2, [276]),                        # un altro porro
 (134.5, 136.1, 2, [2068, 212]),                  # aprilia giovane principe
 (136.1, 138.0, 2, [1860]),                       # ci riconosci a noi
 (138.0, 141.0, 2, [2196, 220]),            # sui muri, sui poster
 (141.0, 144.03, 2, [628, 708, 1606]),            # in tutti i locali
 # ritornello 2
 (144.03, 148.24, 1, [1626, 2730, 1778, 2716, 2258, 1666]),
 (148.24, 154.34, 1, [1768, 1856, 2864, 2072, 1584, 1376, 1752]),
 (154.34, 160.7, 1, [1680, 1792, 1744, 1712, 1806, 1836, 1852, 1592, 1760]),
 (160.7, 168.04, 1, [1608, 2737, 1786, 2794, 1624, 1800, 1660, 2260, 1744, 1616]),
 # outro
 (168.04, 184.5, 2, [2640, 2644, 1620, 2070, 2064, 3012, 3020, 1524]),
]
