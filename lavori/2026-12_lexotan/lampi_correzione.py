import cv2,numpy as np,subprocess,os
SRC=os.environ.get('SRC','dl/master.mov')
cv2.setNumThreads(4)
W,H=1920,1080
def rd(s,c):
    b=subprocess.run(['ffmpeg','-v','error','-ss',str(s/25),'-i',SRC,'-frames:v',str(c),'-pix_fmt','yuv420p','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(c,-1)
def sp(a): return a[:W*H].reshape(H,W),a[W*H:W*H*5//4].reshape(H//2,W//2),a[W*H*5//4:].reshape(H//2,W//2)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
gx,gy=np.meshgrid(np.arange(W//2,dtype=np.float32),np.arange(H//2,dtype=np.float32))
def fix(bad,good):
    Y,*C=sp(bad);y=cv2.resize(Y,(W//2,H//2),interpolation=cv2.INTER_AREA)
    acc=[0,0];wt=0
    for g in good:
        gY,*gC=sp(g);gy2=cv2.resize(gY,(W//2,H//2),interpolation=cv2.INTER_AREA)
        fl=dis.calc(y,gy2,None);mx,my=gx+fl[...,0],gy+fl[...,1]
        wy=cv2.remap(gy2,mx,my,1,borderMode=1).astype(np.float32)
        e=cv2.GaussianBlur(np.abs(wy-y),(0,0),3)
        w=np.exp(-(e/6)**2)+1e-4
        for c in(0,1): acc[c]=acc[c]+w*cv2.remap(gC[c],mx,my,1,borderMode=1).astype(np.float32)
        wt=wt+w
    out=[Y.copy()]
    conf=np.clip(wt/ .5,0,1)
    for c in(0,1):
        t=acc[c]/wt;o=C[c].astype(np.float32)
        d=cv2.GaussianBlur(np.abs(cv2.GaussianBlur(t-o,(0,0),6)),(0,0),4)
        a=conf*np.clip((8-d)/4,0,1)
        out.append(np.clip(o+(t-o)*a+.5,0,255).astype(np.uint8))
    return np.concatenate([x.ravel() for x in out])
def bl(a): return round(sum(float((cv2.GaussianBlur(c[:200].astype(np.float32),(0,0),3)-cv2.GaussianBlur(c[:200].astype(np.float32),(0,0),24)).std()) for c in sp(a)[1:]),2)
if __name__=='__main__':
    v=np.load('mv.npy');m=v[:,0]+v[:,1];n=len(m)
    print('coppie:')
    for k in range(0,16):
        i=120*k; print(k*4.8, [round(float(x),2) for x in m[max(0,i-2):i+6]])
    ph=np.array([np.mean([m[j]-(m[j-1]+m[j+1])/2 for j in range(120+p,n-1,120)]) for p in range(120)])
    print('fasi peggiori',[(int(p),round(float(ph[p]),2)) for p in np.argsort(-ph)[:6]])
    R=[]
    def bgr(a): return cv2.cvtColor(a.reshape(H*3//2,W),cv2.COLOR_YUV2BGR_I420)
    def enh(f):
        y=cv2.cvtColor(f,cv2.COLOR_BGR2YCrCb).astype(np.float32)
        for k in range(3):
            md=np.median(y[30:390,:,k]); y[...,k]=(y[...,k]-md)*(3 if k==0 else 8)+(110 if k==0 else 128)
        return cv2.cvtColor(np.clip(y,0,255).astype('uint8'),cv2.COLOR_YCrCb2BGR)
    for i in(840,1200,1203,1680):
        q=rd(i-1,3);g=[q[2]] if i==1680 else [q[0],q[2]];o=fix(q[1],g);print(i,'prima',bl(q[1]),'dopo',bl(o),'vicini',bl(q[0]),bl(q[2]))
        R.append(np.hstack([cv2.resize(x,(480,270),interpolation=cv2.INTER_AREA) for x in(bgr(q[1]),bgr(o),enh(bgr(q[1])),enh(bgr(o)))]))
    cv2.imwrite('h.png',np.vstack(R))
