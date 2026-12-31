import subprocess,json,os
B='/tmp/claude-0/s/722618257427/scratchpad/';SRC=B+'live/live.mp4';P=B+'clip1/'
# (inizio, fine, centro x, altezza ritaglio, y)
S=[(5800.95,5802.30,640,525,0),(5802.30,5803.45,690,440,0),
(5817.70,5820.70,800,525,0),(5820.70,5822.55,800,440,20),
(5844.90,5847.10,740,525,0),(5847.10,5848.45,770,430,10),
(5872.40,5874.65,440,525,0),(5874.65,5876.30,440,430,0),(5876.30,5877.95,520,525,0),(5877.95,5879.20,600,430,0),
(5893.90,5895.90,540,525,0),
(7727.75,7730.25,570,600,0),(7730.25,7731.55,430,470,0),(7731.55,7734.55,600,600,0),(7734.55,7737.88,470,480,0),
(7741.123,7744.12,560,600,0),(7744.12,7745.0,560,520,0),(7745.0,7747.86,540,600,0)]
FPS=30;VW,VH=1080,1240
os.makedirs(B+'c1/s',exist_ok=True);t=0;M=[];ps=[]
for i,(a,b,cx,h,y) in enumerate(S):
    n=round((b-a)*FPS);w=round(h*VW/VH/2)*2;x=max(0,min(1280-w,cx-w//2))
    M.append((a,a+n/FPS,t));t+=n/FPS
    vf=(f"fps={FPS},crop={w}:{h}:{x}:{y},hqdn3d=2:1.5:3:3,scale={VW}:{VH}:flags=lanczos,unsharp=5:5:0.7,"
        "eq=contrast=1.13:saturation=1.08:gamma=1.04,curves=b='0/0.03 1/0.95',noise=alls=11:allf=t,format=yuv420p")
    ps.append(subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-i',SRC,'-frames:v',str(n),'-an','-vf',vf,'-c:v','libx264','-crf','15','-preset','fast','-g','15',B+f'c1/s/{i:02d}.mp4']))
    if len(ps)==3:[p.wait() for p in ps];ps=[]
[p.wait() for p in ps]
open(B+'c1/s/l.txt','w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(S))))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-i',B+'c1/s/l.txt','-c','copy',P+'assets/video.mp4'],check=True)

# audio: unisce i tagli contigui, dissolvenze di 12 ms, poi master
g=[]
for a,b,o in M:
    if g and abs(g[-1][1]-a)<.03: g[-1][1]=b+0
    else: g.append([a,b])
tot=t;o=[]
for a,b,tt in M:
    if not o or abs(o[-1][1]-a)>.03:o.append([a,b,tt])
    else:o[-1][1]=b
json.dump(dict(O=[(x[0],x[2]) for x in o],TOT=tot),open(B+'c1/audio.json','w'))
def T(s):
    for a,b,o in M:
        if a-.02<=s<b+.001:return round(o+max(0,s-a),3)
    raise SystemExit(f'fuori taglio {s}')
# pagine: (stile, fine, [(parola, inizio)])
G=[('n',5802.0,[('FACCIAMO',5800.97),('UN BEAT',5801.1),('DI QUELLI',5801.38)]),
('p',5803.42,[('UN BEAT',5802.35),('DI MERDA',5802.8)]),
('n',5819.1,[('DISSIAMO',5817.76),('IL PRODUCER',5818.35),('CHE HA FATTO',5818.75)]),
('p',5822.5,[('MA CHE',5819.3),('+CAZZO',5820.75),('DI BEAT È',5821.35),('+QUESTO?',5822.02)]),
('n',5847.08,[('CHI CAZZO',5845.02),('HA SCELTO',5846.42),('+QUESTO',5846.88)]),
('p',5848.43,[('GOOFY',5847.14),('ASS BEAT',5847.66)]),
('n',5874.65,[('MA CHI',5872.52),('+CAZZO',5873.56),('HA SCELTO',5873.96),('+QUESTO',5874.36)]),
('p',5876.2,[('GOOFY',5874.7),('+ASS',5875.1),('BEAT?',5875.48)]),
('n',5877.9,[('MA SENZA',5876.44),('TUNE!',5877.2)]),
('p',5879.18,[('SENZA',5878.06),('TUNE?',5878.58)]),
('n',7730.25,[('MA CHI',7727.86),('+CAZZO',7729.14),('HA SCELTO',7729.52),('+QUESTO',7729.92)]),
('p',7731.52,[('GOOFY',7730.3),('+ASS',7730.66),('BEAT?',7731.06)]),
('n',7732.95,[('SIAMO GIÙ',7731.58),('DALLE 5',7732.26)]),
('n',7734.55,[('LO ROMPO',7732.96),('PURE SE',7733.68),('+È WEAK',7734.18)]),
('n',7736.42,[('QUESTO BEAT',7734.58),('È UN LUPPONE',7735.5)]),
('p',7737.86,[('E IL PRODUCER',7736.42),('È UN BITCH',7737.1)]),
('n',7743.43,[('SE NASCEVO',7741.2),('COME IL PROD',7742.16),('DI STO BEAT',7742.8)]),
('p',7744.85,[('NON FACEVO',7743.44),('MUSICA',7744.12)]),
('n',7746.38,[('PERCHÉ',7744.86),('+SMETTEVO',7745.02),('SUBITO',7745.74)]),
('p',7747.84,[('AVREI CAPITO',7746.38),('TUTTO',7747.3)])]
D=[dict(k=k,e=T(e),w=[(x,T(s)) for x,s in w]) for k,e,w in G]
json.dump(dict(tot=round(tot,3),song=T(7727.75),jump=T(7741.13),laugh=T(5893.95),g=D),open(B+'c1/dati.json','w'),ensure_ascii=False)
print(tot,o)
