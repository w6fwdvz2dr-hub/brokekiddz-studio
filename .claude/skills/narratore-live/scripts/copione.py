"""Fa parlare il copione del narratore con la trascrizione: python copione.py scaletta.py"""
import sys, json, runpy
C = runpy.run_path(sys.argv[1]); T = json.load(open(C['TRASCRIZIONE'])); err = 0
nome = lambda s: s['chi'] + ('' if s['sicuro'] else ' ?')
def uguale(a, b): return a.lower().split()[0] == b.lower().split()[0]   # "DEBBO canta" vale DEBBO
for i, e in enumerate(C['EVENTI']):
    if e.get('rip'):
        a, b = e['rip'][:2]; d = [s for s in T if s['a'] < b and s['b'] > a]
        print(f"   riparte: {' / '.join(nome(s) + ': ' + s['testo'] for s in d) or 'NIENTE TRASCRITTO'}"); continue
    t = e['t']; prima = [s for s in T if s['b'] <= t + .15][-2:]; dopo = [s for s in T if s['a'] >= t - .15][:2]; dentro = [s for s in T if s['a'] + .15 < t < s['b'] - .15]
    print(f"\n{i}) {int(t // 60)}:{t % 60:05.2f}")
    for s in prima: print(f"   prima  {nome(s)}: {s['testo']}")
    print('   NARRATORE', e['p'], 'a ' + e['a'] if e.get('a') else '')
    for s in dopo: print(f"   dopo   {nome(s)}: {s['testo']}")
    A = []
    if dentro: A.append(f"interrompe a meta' frase «{dentro[0]['testo']}»: sposta a {dentro[0]['a']:.2f} o {dentro[0]['b']:.2f}")
    if prima and t - prima[-1]['b'] > 4 and not dentro: A.append("l'ultima frase trascritta e' lontana: riascolta quel tratto")
    if e.get('a') and prima and not uguale(prima[-1]['chi'], e['a']): A.append(f"parla a {e['a']} ma prima ha parlato {nome(prima[-1])}")
    if e.get('canta'):
        if dopo and not uguale(dopo[0]['chi'], e['canta']): A.append(f"annuncia {e['canta']} ma dopo si sente {nome(dopo[0])}")
        if prima and uguale(prima[-1]['chi'], e['canta']): A.append(f"{e['canta']} ha gia' attaccato: anticipa")
    for x in A: print('   !!', x); err += 1
# la voce annuncia, poi parte il capitolo
for c in C.get('CAPITOLI', []):
    for e in C['EVENTI']:
        if e.get('p') and (-3 < e['t'] - c < .8 or 2.2 < e['t'] - c < 15): print(f"   !! {int(e['t'] // 60)}:{e['t'] % 60:04.1f} e' a {e['t'] - c:+.1f} s dal cartello di {int(c // 60)}:{c % 60:04.1f}: mettilo sul cartello posato, 1-2 s dopo che entra"); err += 1
# quanto parla: deve staccare una cosa dall'altra, non riempire
V = [(e['t'], sum(b - a for a, b, _ in e['p'])) for e in C['EVENTI'] + C.get('SOPRA', []) if e.get('p')]; V.sort(); tot = sum(d for _, d in V)
fine = max(s['b'] for s in T); print(f"\nIl narratore parla {tot:.0f} s su {fine:.0f} ({100 * tot / fine:.0f}%), {len(V)} volte")
if tot > .08 * fine: print("   !! parla troppo: sopra l'8%. Togli quello che spiega cio' che si vede gia'"); err += 1
for (a, _), (b, _) in zip(V, V[1:]):
    if 1 < b - a < 45 and a > 35: print(f"   !! {int(a // 60)}:{a % 60:02.0f} e {int(b // 60)}:{b % 60:02.0f} sono troppo vicini: tieni il migliore"); err += 1
print(f'\n{err} avvisi' if err else '\nTutto torna')
