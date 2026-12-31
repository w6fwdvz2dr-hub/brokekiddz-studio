import subprocess,re,numpy as np,wave
B='/tmp/claude-0/s/722618257427/scratchpad/';SR=48000
import json;_=json.load(open(B+'c1/audio.json'));O=_['O'];TOT=_['TOT']
out=np.zeros((round(TOT*SR),2))
def lufs(x):
    r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-f','f32le','-ar','48000','-ac','2','-i','pipe:','-af','ebur128','-f','null','-'],input=None if 0 else x.astype(np.float32).tobytes(),capture_output=True) if 0 else subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar','48000','-ac','2','-i','pipe:','-af','ebur128','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True)
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r.stderr.decode())[-1])
for k,(a,o) in enumerate(O):
    i=round(o*SR);j=round(O[k+1][1]*SR) if k+1<len(O) else len(out);n=j-i
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(n/SR+.2),'-i',B+'live/live.mp4','-vn','-af','aresample=48000:async=1:first_pts=0','-ac','2','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.float32).reshape(-1,2)[:n].astype(float);assert len(x)==n,(k,len(x),n)
    l=lufs(x);t=-14.0 if k>=5 else -15.0;x=x*10**((t-l)/20);print(k,l,round(20*np.log10(abs(x).max()),1))
    f=round(.008*SR);r_=np.linspace(0,1,f)[:,None]
    x[:f]*=r_;x[-f:]*=r_[::-1];out[i:j]=x
w=wave.open(B+'c1/raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out*.5,-1,1)*32767).astype(np.int16).tobytes());w.close()
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',B+'c1/raw.wav','-af','volume=6dB:precision=double,alimiter=limit=0.8:level=0:attack=3:release=60:latency=1','-c:a','pcm_s16le',B+'clip1/assets/audio.wav'],check=True)
