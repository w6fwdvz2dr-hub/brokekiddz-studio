"""componi3d.py video.mp4 cartella_lettere cartella_sagome uscita.mp4 da a : lettere 3D dietro le persone"""
import sys,os,subprocess,numpy as np,cv2
V,L,M,O=sys.argv[1:5];a,b=map(float,sys.argv[5:7]);W,H=1920,1080
r=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',V,'-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-ss',str(a),'-t',str(b-a),'-i',V,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','256k','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',O],stdin=subprocess.PIPE)
n=round(a*25);rng=np.random.default_rng(1)
lo=lambda x,s:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//4,H//4),interpolation=3),(0,0),s/4),(W,H))
while True:
    q=r.stdout.read(W*H*3)
    if len(q)<W*H*3:break
    f=np.frombuffer(q,np.uint8).reshape(H,W,3);p=f'{L}/{n:05d}.png'
    t=cv2.imread(p,-1) if os.path.exists(p) else None
    if t is not None and t[...,3].any():
        F=f.astype(np.float32);t=cv2.GaussianBlur(t,(0,0),.7).astype(np.float32);A=t[...,3:]/255
        T=t[...,:3]/np.maximum(A,1e-3)*A if False else t[...,:3]*1.0
        m=cv2.imread(f'{M}/{n:05d}.png',0).astype(np.float32)/255
        m=np.clip((m-.08)/.84,0,1)
        sh=lo(np.roll(A[...,0],(14,10),(0,1)),22)[...,None];glow=lo(t[...,:3]*A,38)
        out=F*(1-.55*sh)
        T=T*np.array([.97,1.0,.985],np.float32)*(1-.45*lo(m,26)[...,None])+rng.normal(0,3,(H,W,1)).astype(np.float32)
        out=out*(1-A)+T*A+glow*.16
        out=out*(1-m[...,None])+F*m[...,None];f=np.clip(out,0,255).astype(np.uint8)
    w.stdin.write(f.tobytes());n+=1
w.stdin.close();sys.exit(w.wait())
