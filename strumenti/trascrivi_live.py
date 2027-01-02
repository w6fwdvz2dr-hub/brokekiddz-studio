"""Trascrive un wav lungo a blocchi, riprendibile. Uso: trascrivi_live.py voce.wav cartella modello [inizio fine]"""
import sys, os, json, time, wave
import numpy as np
from faster_whisper import WhisperModel
src, out, mod = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
w = wave.open(src); sr = w.getframerate(); tot = w.getnframes() / sr
a0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0
a1 = min(float(sys.argv[5]), tot) if len(sys.argv) > 5 else tot
m = WhisperModel(mod, device="cpu", compute_type="int8", cpu_threads=2)
B = 600; t = a0
while t < a1:
    f = f"{out}/{int(t):06d}.json"; d = min(B, a1 - t)
    if not os.path.exists(f):
        w.setpos(int(t * sr))
        x = np.frombuffer(w.readframes(int(d * sr)), np.int16).astype(np.float32) / 32768
        c = time.time()
        segs, _ = m.transcribe(x, language="it", beam_size=2, temperature=0, condition_on_previous_text=False,
                               word_timestamps=True, vad_filter=True, hallucination_silence_threshold=2)
        r = [dict(a=round(t+s.start,2), b=round(t+s.end,2), t=s.text.strip(), lp=round(s.avg_logprob,2), ns=round(s.no_speech_prob,2),
                  w=[(k.word.strip(), round(t+k.start,2), round(t+k.end,2)) for k in s.words or []]) for s in segs]
        json.dump(r, open(f+".tmp", "w"), ensure_ascii=False); os.rename(f+".tmp", f)
        print(f"{int(t//60)}-{int((t+d)//60)} min: {len(r)} frasi, {time.time()-c:.0f}s", flush=True)
    t += B
