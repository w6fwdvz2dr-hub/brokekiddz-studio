"""Trascrive e mette un nome alle voci.
python chi_parla.py audio.(mp4|wav) campioni.json uscita.json [da:a ...]
campioni.json: {"dearwave": [[12.0, 30.5]], "DEBBO canta": [[211, 229]]}  (secondi in cui parla solo lui)
Serve: pip install faster-whisper speechbrain torchaudio. I modelli si scaricano da Hugging Face."""
import sys, json, subprocess, numpy as np

R = 16000
def leggi(f, da=0, durata=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(da)] + (['-t', str(durata)] if durata else []) + ['-i', f, '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, 'float32')

class Voci:
    def __init__(s, x, campioni, L=2.0):
        import torch
        from speechbrain.inference.speaker import EncoderClassifier
        s.t, s.x, s.L = torch, x, L
        s.m = EncoderClassifier.from_hparams('speechbrain/spkrec-ecapa-voxceleb', run_opts={'device': 'cpu'})
        s.E = {}
        for k, v in campioni.items():
            ts = [t for a, b in v for t in np.arange(a, max(b - L, a) + .01, L / 2) if s.forte(t)]
            if ts: s.E[k] = s.emb(ts)
            else: print('campione troppo piano:', k)
    def forte(s, t): return np.sqrt((s.x[int(t * R):int((t + s.L) * R)] ** 2).mean()) > .006
    def emb(s, ts):
        n = int(s.L * R); X = np.zeros((len(ts), n), 'float32')
        for i, t in enumerate(ts): q = s.x[int(t * R):int(t * R) + n]; X[i, :len(q)] = q
        e = s.m.encode_batch(s.t.tensor(X)).squeeze(1).numpy()
        return e / np.linalg.norm(e, axis=1, keepdims=True)
    def punti(s, e): return {k: float(v.mean(0) @ e) for k, v in s.E.items()}
    def prova(s):
        for k, E in s.E.items():
            ok = 0
            for i, e in enumerate(E):
                resto = np.delete(E, [q for q in (i - 1, i, i + 1) if 0 <= q < len(E)], 0)
                if not len(resto): continue
                p = s.punti(e); p[k] = float(resto.mean(0) @ e); ok += max(p, key=p.get) == k
            print(f'campione {k}: riconosciuto {ok} su {len(E)}' + ('' if ok >= .8 * len(E) else '  <-- NON AFFIDABILE, cambia campione'))
    def chi(s, a, b):
        ts = list(np.arange(a, max(b - s.L, a) + .01, s.L / 2)); P = [s.punti(e) for e in s.emb(ts)]
        m = {k: np.mean([p[k] for p in P]) for k in s.E}; o = sorted(m, key=m.get, reverse=True)
        d = m[o[0]] - (m[o[1]] if len(o) > 1 else 0)
        return o[0], bool(m[o[0]] > .15 and d > .07), round(float(m[o[0]]), 2)

if __name__ == '__main__':
    f, camp, out = sys.argv[1:4]; x = leggi(f); v = Voci(x, json.load(open(camp))); v.prova()
    from faster_whisper import WhisperModel
    w = WhisperModel('large-v3-turbo', compute_type='int8'); r = []
    tratti = [tuple(map(float, z.split(':'))) for z in sys.argv[4:]] or [(0, len(x) / R)]
    for a, b in tratti:
        y = leggi(f, a, b - a)
        for s in w.transcribe(y, language='it', word_timestamps=True, condition_on_previous_text=False)[0]:
            i, j = a + s.start, a + s.end; n, sicuro, p = v.chi(i, j)
            r.append(dict(a=round(i, 2), b=round(j, 2), chi=n, sicuro=sicuro, punti=p, testo=s.text.strip()))
            print(f"{i:8.1f}-{j:<8.1f}{n + ('' if sicuro else ' ?'):<16}{s.text.strip()}", flush=True)
    json.dump(r, open(out, 'w'), ensure_ascii=False, indent=1)
