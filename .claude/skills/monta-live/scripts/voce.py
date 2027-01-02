"""Attrezzi per la voce: tempi veri delle parole, confronto fra testi, fine vera di una parola.
Lavora SOLO sulla voce separata dalla base (audio-separator, UVR-MDX-NET-Voc_FT)."""
import re, subprocess, functools
import numpy as np

SR = 16000
MODELLO = 'jonatasgrosman/wav2vec2-large-xlsr-53-italian'

def leggi(f, a, d, sr=SR):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-ss', f'{max(0, a):.4f}', '-t', f'{d:.4f}',
                        '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)

@functools.lru_cache(1)
def _modello():
    import torch
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    torch.set_num_threads(2)
    return torch, Wav2Vec2Processor.from_pretrained(MODELLO), Wav2Vec2ForCTC.from_pretrained(MODELLO, use_safetensors=True).eval()

@functools.lru_cache(64)
def _logit(f, a, d):
    torch, p, m = _modello()
    x = leggi(f, a, d)
    with torch.no_grad():
        L = torch.log_softmax(m(p(x, sampling_rate=SR, return_tensors='pt').input_values).logits[0], -1).numpy()
    return L, len(x) / SR / len(L)

def _token(testo):
    V = _modello()[1].tokenizer.get_vocab(); tok, own = [], []
    parole = testo.split()
    for i, w in enumerate(parole):
        c = [V[k] for k in re.sub(r"[^a-zàèéìòù']", '', w.lower()) if k in V]
        if not c: continue
        if tok: tok.append(V['|']); own.append(-1)
        tok += c; own += [i] * len(c)
    return parole, np.array(tok), own, V.get('<pad>', 0)

def allinea(f, a, d, testo):
    """Testo GIUSTO + voce separata -> [(parola, inizio, fine)] in secondi del file. Bordi liberi."""
    L, s = _logit(f, a, d); parole, tok, own, b = _token(testo); T, J = len(L), len(tok)
    D = np.full((T + 1, J + 1), -1e9); D[:, 0] = 0; K = np.zeros((T + 1, J + 1), bool)
    for t in range(1, T + 1):
        st = D[t-1, 1:] + np.maximum(L[t-1, b], L[t-1, tok]); go = D[t-1, :-1] + L[t-1, tok]
        K[t, 1:] = go > st; D[t, 1:] = np.maximum(st, go)
    t, j, p = int(np.argmax(D[:, J])), J, [0] * J
    while j > 0:
        if K[t, j]: p[j-1] = t - 1; j -= 1
        t -= 1
    out = []
    for i, w in enumerate(parole):
        q = [p[k] for k in range(J) if own[k] == i]
        if q: out.append((w, round(a + min(q) * s, 3), round(a + (max(q) + 1) * s, 3)))
    return out

def punteggio(f, a, d, testo):
    """Quanto il testo spiega TUTTO il pezzo (piu' alto = meglio). Per scegliere fra due frasi dubbie."""
    import torch
    L, _ = _logit(f, a, d); _, tok, _, b = _token(testo)
    return round(-float(torch.nn.functional.ctc_loss(torch.tensor(L)[:, None], torch.tensor(tok)[None], [len(L)], [len(tok)], blank=b, reduction='sum')), 1)

def fine_parola(f, fine, prossima=None, massimo=.6, soglia=20):
    """Dove la voce si spegne davvero dopo `fine` (dato da allinea). Non supera l'inizio della prossima parola."""
    lim = min(fine + massimo, (prossima - .03) if prossima else 1e9)
    if lim <= fine: return round(max(fine, lim), 3)
    n = int(.02 * SR); x = leggi(f, fine - .4, .4 + lim - fine)
    e = np.array([20 * np.log10(x[i:i+n].std() + 1e-6) for i in range(0, len(x) - n + 1, n)]); k0 = 20
    zitto = e < e[:k0].max() - soglia
    for i in range(k0, min(len(e) - 1, k0 + 17)):
        if zitto[i] and zitto[i+1]: return round(fine + (i - k0) * .02 + .03, 3)
    m = e[k0:k0+15]                                          # parlano di seguito: si taglia nel punto piu' basso tra le due parole
    return round(fine + int(m.argmin()) * .02 + .01, 3) if len(m) else round(lim, 3)
