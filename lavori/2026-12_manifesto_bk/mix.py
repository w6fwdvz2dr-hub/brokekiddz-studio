# Voice + a hit on every cut + ticks on highlighted words + riser into the end card + low drone.
import json, wave, numpy as np
SR=48000; END=31.0
def rd(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if w.getnchannels()==2: x=x.reshape(-1,2).mean(1)
    sr=w.getframerate()
    if sr!=SR: x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    return x
out=np.zeros(int(END*SR))
def put(x,t,g):
    i=int(t*SR); x=x[:len(out)-i]; out[i:i+len(x)]+=x*g
put(rd("work/voce.wav"),0.0,1.0)
fx={n:rd(f"work/sfx/{n}.wav") for n in ("whoosh","impact","riser","tick","glitch")}
cuts=[1.10,4.20,9.20,10.70,13.10,16.70,18.50,22.10,24.70,26.15]
put(fx["impact"],0.0,0.45)
for c in cuts:
    put(fx["whoosh"],c-0.30,0.30); put(fx["impact"],c,0.40)
# extra hit mid-scene so a sound lands about every 3 s in the long scene
put(fx["glitch"],6.1,0.25)
put(fx["riser"],24.95,0.30); put(fx["impact"],26.15,0.6); put(fx["impact"],28.32,0.5)
HL={"APRILIA","2025","MOVIMENTO","EURO","GIGANTESCHI","BUDGET.","RACCOMANDATI,","SPACCARE.","PROGETTO,"}
for w in json.load(open("work/words.json")):
    if w["w"].upper().strip(",.") in {h.strip(",.") for h in HL}: put(fx["tick"],w["s"]+0.06,0.18)
t=np.arange(len(out))/SR
drone=(np.sin(2*np.pi*55*t)+0.5*np.sin(2*np.pi*82.4*t))*0.05*np.clip(t/1.5,0,1)*np.clip((END-t)/1.5,0,1)
out+=drone
out/=max(1,np.max(np.abs(out))/0.95)
w=wave.open("work/mix.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
print("mix ok")
