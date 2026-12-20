# Word timestamps of the voiceover -> work/words.json
import json, wave, numpy as np, sys
from faster_whisper import WhisperModel
w=wave.open("work/v16.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
m=WhisperModel("small",device="cpu",compute_type="int8",download_root="/home/user/brokekiddz-studio/captions/models/whisper")
segs,_=m.transcribe(a,language="it",word_timestamps=True)
out=[{"w":x.word.strip(),"s":round(x.start,2),"e":round(x.end,2)} for s in segs for x in s.words]
json.dump(out,open("work/words.json","w"),ensure_ascii=False)
print(" ".join(f"{o['w']}@{o['s']}" for o in out))
