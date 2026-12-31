import onnxruntime as ort,subprocess,numpy as np,sys,os
VIDEO=os.environ.get('VIDEO','LEXOTAN_IG_pulito.mp4');MT=os.environ.get('MT','mt')
from PIL import Image
a,b=float(sys.argv[1]),float(sys.argv[2]);W,H=1920,1080
m=ort.InferenceSession('models/rvm.onnx',providers=['CPUExecutionProvider'])
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',VIDEO,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
z=lambda:[np.zeros((1,1,1,1),np.float32)]*4
r=z();n=round(a*25);prev=None;new=True
def go(x,r): return m.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.3],np.float32)))
while True:
    q=p.stdout.read(W*H*3)
    if len(q)<W*H*3:break
    f=np.frombuffer(q,np.uint8).reshape(H,W,3);s=f[::20,::20].astype(float).mean(2)
    if prev is not None and np.corrcoef(prev.ravel(),s.ravel())[0,1]<.6: r=z();new=True;print('taglio',n/25,flush=True)
    prev=s;x=((f/255.)**.6).astype(np.float32).transpose(2,0,1)[None]
    if new:
        for _ in range(3): r=go(x,r)[2:]
        new=False
    o=go(x,r);r=o[2:]
    Image.fromarray((o[1][0,0]*255).astype(np.uint8)).save(f'{MT}/{n:05d}.png');n+=1
print('fine',n)
