# Mix v2: voice + dark 90 BPM loop + one real sound per scene (Epidemic Sound files in work/es/).
# python mix2.py -> work/mix.wav
import subprocess, numpy as np, wave
SR=48000; END=31.0
def rd(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def norm(x,peak=1.0): return x/(np.max(np.abs(x))+1e-9)*peak
out=np.zeros(int(END*SR))
def put(x,t,g,dur=None,fade=0.25):
    x=norm(x)
    if dur: x=x[:int(dur*SR)]
    n=len(x); f=min(int(fade*SR),n//2)
    env=np.ones(n); 
    if f: env[:f]=np.linspace(0,1,f); env[-f:]=np.linspace(1,0,f)
    i=int(t*SR); x=(x*env)[:len(out)-i]; out[i:i+len(x)]+=x*g
# scene cuts (same as render.py)
SCN=[(0.0,"rooftop"),(1.10,"town"),(4.20,"crowd"),(9.20,"coins"),(10.70,"moon"),(13.10,"run"),(16.70,"typing"),(18.50,"pencil"),(22.10,"door"),(24.70,"stage"),(26.15,"end")]
# music: dark loop, ducked under the voice, drops out on the 'senza budget' line and comes back hard
loop=norm(rd("work/es/loop.mp3"),1)
mus=np.tile(loop,3)[:len(out)]
t=np.arange(len(out))/SR
env=np.clip(t/0.8,0,1)*0.30
env[(t>15.4)&(t<16.7)]=0.05          # stop before 'il budget viene da sé'
env[t>26.15]=0.38
out+=mus*env
# ambience beds, low
put(rd("work/es/rooftop.mp3"),0.0,0.22,dur=1.4)
put(rd("work/es/town.mp3"),1.10,0.30,dur=3.3)
put(rd("work/es/crowd.mp3"),4.20,0.28,dur=5.1)
put(rd("work/es/coins.mp3"),9.85,0.75,dur=2.0,fade=0.02)     # on 'un euro'
put(rd("work/es/moon.mp3"),10.75,0.40,dur=2.5)
put(rd("work/es/run.mp3"),13.10,0.45,dur=3.4)
put(rd("work/es/typing.mp3"),16.70,0.35,dur=1.9)
put(rd("work/es/pencil.mp3"),18.60,0.45,dur=2.0,fade=0.05)
put(rd("work/es/door.mp3"),22.10,0.80,dur=2.0,fade=0.01)     # slam on the VIP door
put(rd("work/es/stage.mp3"),24.70,0.55,dur=4.5)
# designed hits: intro, the drop on 'tutti possono spaccare', the end card
put(rd("work/es/hit.mp3"),0.0,0.7,dur=3,fade=0.01)
put(rd("work/es/drop.mp3"),26.15,0.8,dur=4.8,fade=0.01)
put(rd("work/voce.wav"),0.0,1.0,fade=0.01)
out=norm(out,0.95)
w=wave.open("work/mix.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print("mix ok")
