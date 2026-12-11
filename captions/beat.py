# Original dark trap bed, 96 BPM (half-time feel), drop at beat 4 = 2.5 s
import numpy as np, wave, sys
SR=48000; BPM=96; B=60/BPM; DUR=float(sys.argv[1]) if len(sys.argv)>1 else 8.2
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(7)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR); 
    if i>=N: return
    s=sig[:N-i]*g; L[i:i+len(s)]+=s*(1-pan)/1; R[i:i+len(s)]+=s*(1+pan)/1
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def kick():
    n=int(.35*SR); t=np.arange(n)/SR; f=45+120*np.exp(-t/.03)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.001,.12)
def b808(freq,length,glide_to=None):
    n=int(length*SR); t=np.arange(n)/SR
    f=np.full(n,freq) if glide_to is None else freq+(glide_to-freq)*np.clip((t-length*.6)/(length*.25),0,1)
    s=np.sin(2*np.pi*np.cumsum(f)/SR); s=np.tanh(2.2*s)*.8
    return s*env(n,.003,length*.9)
def clap():
    n=int(.25*SR); x=rng.standard_normal(n)
    x=np.convolve(x,[1,-1],'same'); e=env(n,.001,.06)
    for d in (.008,.016): e+= np.roll(env(n,.001,.01),int(d*SR))*.6
    return x*e*.5
def hat(open_=False):
    n=int((.18 if open_ else .04)*SR); x=rng.standard_normal(n); x=np.diff(np.concatenate([[0],x]))
    return x*env(n,.0005,.06 if open_ else .012)*.25
def bell(freq,length):
    n=int(length*SR); t=np.arange(n)/SR
    s=np.sin(2*np.pi*freq*t)+.5*np.sin(2*np.pi*freq*2.76*t)*np.exp(-t/.3)+.3*np.sin(2*np.pi*freq*5.4*t)*np.exp(-t/.1)
    return s*env(n,.002,.9)*.18
note=lambda m:440*2**((m-69)/12)
# minor bell motif (C# minor-ish), whole clip
mel=[73,76,80,76, 73,76,81,80]
for k in range(int(DUR/(B/2))):
    add(bell(note(mel[k%8]),1.2),k*B/2, pan=(-.3 if k%2 else .3))
DROP=4*B
# intro riser
n=int(DROP*SR); x=rng.standard_normal(n)*np.linspace(0,1,n)**3*.12; add(x,0)
# drums + 808 after drop
bass=[(0,49,1.5,None),(1.5,49,.5,None),(2,52,1.5,None),(3.5,47,.5,49)]
bar=0
while DROP+bar*4*B<DUR:
    t0=DROP+bar*4*B
    for b in (0,1.5,2.5): add(kick(),t0+b*B,g=.9)
    add(clap(),t0+1*B); add(clap(),t0+3*B)
    for s in range(16):
        tt=t0+s*B/4
        if s in (7,15): 
            for r in range(3): add(hat(),tt+r*B/12,pan=.2,g=.7)
        else: add(hat(open_=(s==10)),tt,pan=.2)
    for b,m,ln,gl in bass: add(b808(note(m-12),ln*B,None if gl is None else note(gl-12)),t0+b*B,g=.7)
    bar+=1
# master: soft clip, fade out last 0.6 s
st=np.stack([L,R],1); st=np.tanh(st*1.3); st/=np.max(np.abs(st))*1.3
f=int(.6*SR); st[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open("work/beat.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print("ok", DUR)
