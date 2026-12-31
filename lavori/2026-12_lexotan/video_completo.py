"""video_completo.py pulito.mp4 dietro/ davanti/ sagome/ uscita.mp4 [n0 n1] : monta testo 2D + lettere 3D (solo immagini, fotogrammi n0..n1; audio aggiunto da monta.sh)"""
import sys,os,subprocess,numpy as np,cv2
V,L,LF,M,O=sys.argv[1:6];n0,n1=(int(x) for x in (sys.argv[6:8] or (0,1825)));W,H=1920,1080;Q=os.path.dirname(os.path.abspath(__file__))
src=open(Q+'/testo_video.py').read().split('n0,n1=')[0];sys.argv=['x',V,os.environ.get('TESTO',Q+'/testo_2d.json'),O];g={'__file__':Q+'/testo_video.py'};exec(src,g)
r=subprocess.Popen(['ffmpeg','-v','error',*(['-ss',f'{n0/25-.01:.3f}'] if n0 else []),'-i',V,'-frames:v',str(n1-n0),'-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264',*os.environ.get('QUAL','-preset fast -crf 15 -maxrate 50M -bufsize 100M').split(),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',O],stdin=subprocess.PIPE)
rng=np.random.default_rng(n0+1);n=n0;manca=[]
lo=lambda x,s:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//4,H//4),interpolation=3),(0,0),s/4),(W,H))
def su(F,t,m,forza=.55):
    t=cv2.GaussianBlur(t,(0,0),.7).astype(np.float32);A=t[...,3:]/255
    sh=lo(np.roll(A[...,0],(14,10),(0,1)),22)[...,None];gl=lo(t[...,:3]*A,38)
    T=t[...,:3]*np.array([.97,1,.985],np.float32)
    if m is not None: T=T*(1-.45*lo(m,26)[...,None])
    T=T+rng.normal(0,3,(H,W,1)).astype(np.float32)
    o=F*(1-forza*sh)*(1-A)+T*A+gl*.16
    return o if m is None else o*(1-m[...,None])+F*m[...,None]
def leggi(d):
    p=f'{d}/{n:05d}.png';t=cv2.imread(p,-1) if os.path.exists(p) else None
    return t if t is not None and t[...,3].any() else None
while True:
    q=r.stdout.read(W*H*3)
    if len(q)<W*H*3:break
    f=np.frombuffer(q,np.uint8).reshape(H,W,3);a,b=leggi(L),leggi(LF);z=g['frame'](n/25)
    if a is not None or b is not None or any(z[3::4004]) or any(z[3::4]):
        F=f.astype(np.float32)
        if a is not None:
            mp=f'{M}/{n:05d}.png'
            if not os.path.exists(mp): manca.append(n);m=np.zeros((H,W),np.float32)
            else: m=np.clip((cv2.imread(mp,0).astype(np.float32)/255-.08)/.84,0,1)
            F=su(F,a,m)
        if b is not None: F=su(F,b,None,.7)
        Z=np.frombuffer(z,np.uint8).reshape(H,W,4).astype(np.float32);k=Z[...,3:]/255;F=F*(1-k)+Z[...,2::-1]*k
        f=np.clip(F,0,255).astype(np.uint8)
    w.stdin.write(f.tobytes());n+=1
w.stdin.close();print('fotogrammi',n-n0,'sagome mancanti',manca,'exit',w.wait())
