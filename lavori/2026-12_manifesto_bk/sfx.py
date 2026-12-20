# Synthesize attention sounds: whoosh, impact (boom+click), riser, tick. 48 kHz mono wav.
import numpy as np, wave, os
SR=48000; os.makedirs("work/sfx",exist_ok=True)
rng=np.random.default_rng(7)
def save(n,x):
    x=x/np.max(np.abs(x)+1e-9)*0.9
    with wave.open(f"work/sfx/{n}.wav","wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes())
def bp_noise(dur,f0,f1):
    n=int(SR*dur); x=rng.standard_normal(n); X=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR)
    out=np.zeros(n)
    # sweep via short windows
    seg=1024; y=np.zeros(n)
    for s in range(0,n,seg):
        fc=f0+(f1-f0)*s/n; ch=x[s:s+seg]; C=np.fft.rfft(ch,seg); ff=np.fft.rfftfreq(seg,1/SR)
        C*=np.exp(-((np.log(ff+1)-np.log(fc))**2)/0.35); y[s:s+seg]=np.fft.irfft(C,seg)[:len(ch)]
    return y
t=lambda d: np.arange(int(SR*d))/SR
# whoosh 0.45s
d=0.45; e=np.sin(np.pi*t(d)/d)**2; save("whoosh",bp_noise(d,400,4000)*e)
# impact 0.9s: sub boom + click + noise burst
d=0.9; tt=t(d); boom=np.sin(2*np.pi*(55*tt-15*tt**2))*np.exp(-tt*4)
click=rng.standard_normal(len(tt))*np.exp(-tt*60)*0.6
save("impact",boom+click)
# riser 1.2s
d=1.2; tt=t(d); r=bp_noise(d,300,6000)*(tt/d)**2+0.3*np.sin(2*np.pi*(200*tt+400*tt**2))*(tt/d)**2; save("riser",r)
# tick 0.08s
d=0.08; tt=t(d); save("tick",np.sin(2*np.pi*2200*tt)*np.exp(-tt*70))
# glitch 0.25
d=0.25; tt=t(d); g=np.sign(np.sin(2*np.pi*90*tt))*rng.standard_normal(len(tt))*0.5*(rng.random(len(tt))>0.5); save("glitch",g*np.exp(-tt*8))
print(os.listdir("work/sfx"))
