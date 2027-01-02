"""Suoni del pacchetto, sintetizzati da zero: nessun campione, nessun copyright. Uso: python3 suoni.py"""
import os, wave, numpy as np
SR = 48000; QUI = os.path.dirname(os.path.abspath(__file__)); r = np.random.default_rng(41)
def salva(n, x, picco):
    x = np.asarray(x); x = x / np.abs(x).max() * 10 ** (picco / 20)
    with wave.open(f"{QUI}/suoni/{n}.wav", "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes())
def banda(x, lo, hi):
    F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1/SR); g = np.exp(-(np.log(np.maximum(f, 1)/np.sqrt(lo*hi)) / np.log(hi/lo) * 1.7) ** 4)
    return np.fft.irfft(F * (g[:, None] if x.ndim > 1 else g), len(x), axis=0)
def riverbero(x, s=1.4, q=.35):
    n = int(SR * s); ir = r.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / SR * 5 / s)[:, None]; ir = banda(ir, 400, 7000); ir /= np.sqrt((ir**2).sum(0))
    L = len(x) + n; W = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:len(x)]
    return x + q * W

def uccello(f0, f1, d, vib=0, fv=28):
    t = np.arange(int(SR*d))/SR; f = f0 + (f1-f0)*np.sin(np.pi/2*t/d) + vib*np.sin(2*np.pi*fv*t)
    return (np.sin(2*np.pi*np.cumsum(f)/SR) + .12*np.sin(4*np.pi*np.cumsum(f)/SR)) * np.sin(np.pi*np.minimum(t/d, 1))**1.3
def pace(dur=6.0):
    N = int(SR*dur); t = np.arange(N)/SR; x = np.zeros((N, 2)); u = np.zeros((N, 2))
    for k, f in enumerate((130.8, 196.0, 246.9, 293.7, 329.6, 493.9)):       # do maj9, morbido
        for c in (0, 1):
            x[:, c] += np.sin(2*np.pi*f*(1+(c-.5)*.0016)*t + k) * (.8+.2*np.sin(2*np.pi*(.11+.03*k)*t+k)) / (1+k*.45)
    x *= np.minimum(t/.25, 1)[:, None] * .11
    x += banda(r.normal(0, 1, (N, 2)), 500, 2600) * .05 * (.8+.2*np.sin(2*np.pi*.4*t))[:, None]   # ruscello/aria
    def metti(s, at, pan, g):
        i = int(at*SR); s = s[:max(0, N-i)]; u[i:i+len(s), 0] += s*g*(1-pan); u[i:i+len(s), 1] += s*g*pan
    at = .12
    while at < dur-.3:                                                         # richiamo principale
        for j in range(3): metti(uccello(3900-250*j, 3100-200*j, .11), at+j*.16, .3, .32)
        metti(uccello(2900, 4300, .22, 160), at+.52, .34, .30); at += 1.65
    at = .78
    while at < dur-.3:                                                         # risposta lontana, trillo
        for j in range(7): metti(uccello(5200, 4500, .045), at+j*.062, .8, .15)
        at += 2.1
    x += riverbero(u, 1.6, .5)
    return x
def stampa(dur):
    "testina termica + motorino passo passo, 10 righe al secondo"
    N = int(SR*dur); t = np.arange(N)/SR; fase = (t*10) % 1
    m = np.sign(np.sin(2*np.pi*410*t))*.3 + np.sin(2*np.pi*820*t)*.25 + np.sin(2*np.pi*1230*t)*.2
    x = (m + banda(r.normal(0, 1, N), 1800, 8000)*.8) * (fase < .66) * np.minimum(fase*40, 1)
    x = banda(x, 300, 9000); x *= np.minimum(1, np.minimum(t, dur-t)*200)
    return np.stack([x, x], 1)
def strappo(dur=.4):
    N = int(SR*dur); t = np.arange(N)/SR; g = r.random(N) < (.004+.02*t/dur)
    x = banda(r.normal(0, 1, N), 1500, 11000) * (.35 + np.convolve(g*1., np.exp(-np.arange(500)/90), "same")) * (t/dur)**.5 * np.minimum(1, (dur-t)*30)
    return np.stack([x, x*.92], 1)
def scatto():
    N = int(SR*.12); t = np.arange(N)/SR
    x = banda(r.normal(0, 1, N), 900, 6000)*np.exp(-t*160) + .8*np.sin(2*np.pi*95*t)*np.exp(-t*45)
    return np.stack([x, x], 1)
if __name__ == "__main__":
    salva("pace_dei_sensi", pace(), -13); salva("stampa_lunga", stampa(.9), -13); salva("stampa_media", stampa(.4), -14)
    salva("stampa_corta", stampa(.2), -15); salva("strappo", strappo(), -11); salva("scatto", scatto(), -8)
