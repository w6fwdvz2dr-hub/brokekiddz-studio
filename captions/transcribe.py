import sys, subprocess, json, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", download_root="models/whisper")
out = {}
for path in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32)/32768
    segs,_ = m.transcribe(a, language="it", word_timestamps=True)
    words = [dict(w=w.word.strip(), s=round(w.start,2), e=round(w.end,2)) for s in segs for w in s.words]
    out[path] = words
    print(path, "|", " ".join(x["w"] for x in words), flush=True)
json.dump(out, open("output/words_all.json","w"), ensure_ascii=False, indent=1)
