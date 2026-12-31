"""SRC=video DST=uscita PASSO=distanza tra i due lampi (3 prima versione, 2 finale) python lampi_master.py"""
import os,subprocess,numpy as np,cv2,json
from lampi_correzione import rd,fix,bl,W,H,SRC
DST=os.environ.get('DST','LEXOTAN_IG_pulito.mp4');PASSO=int(os.environ.get('PASSO',3))
bad=[i for k in range(1,16) for i in(120*k,120*k+PASSO) if i<1824]
def th(a): return cv2.resize(a[:W*H].reshape(H,W),(64,36),interpolation=cv2.INTER_AREA).astype(np.float32).ravel()
F={};log=[]
for i in bad:
    q=rd(i-1,3);c=[float(np.corrcoef(th(q[1]),th(q[j]))[0,1]) for j in(0,2)]
    l=[float(abs(th(q[1]).mean()-th(q[j]).mean())) for j in(0,2)]
    g=[q[j] for j,cc,ll in((0,c[0],l[0]),(2,c[1],l[1])) if cc>.4 and ll<8]
    if g: F[i]=fix(q[1],g)
    log.append((i,round(i/25,2),len(g),bl(q[1]),bl(F[i]) if g else None,bl(q[0]),bl(q[2])));print(*log[-1],flush=True)
s=W*H*3//2
r=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=subprocess.PIPE)
w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','25','-i','-','-i',SRC,'-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264',*os.environ.get('QUAL','-preset fast -crf 15 -maxrate 50M -bufsize 100M').split(),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',DST],stdin=subprocess.PIPE)
n=0
while True:
    b=r.stdout.read(s)
    if len(b)<s:break
    w.stdin.write(F[n].tobytes() if n in F else b);n+=1
w.stdin.close();print('fotogrammi',n,'corretti',len(F),'exit',w.wait())
