"""Layout animati OBS a scontrino, per la fonte Browser (1920x1080, sfondo trasparente). Ogni .html e' autonomo: font e loghi sono dentro.
python3 fai_layout.py            -> gli html
python3 fai_layout.py prova N CAM1 CAM2 USCITA.mp4  -> anteprima del layout N con due video al posto delle camere"""
import base64, io, random, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent; B=D.parents[1]/'brand'
b64=lambda b,m:f'data:{m};base64,'+base64.b64encode(b).decode()
def png(im): f=io.BytesIO(); im.save(f,'PNG',optimize=True); return b64(f.getvalue(),'image/png')
L=Image.fromarray(np.array(Image.open(B/'live_kick/schermata_base.webp').convert('RGB').crop((1035,335,1805,705))).min(2)).resize((1540,740),Image.LANCZOS)   # B* intero
al=np.clip((np.array(L).astype(float)-150)/60,0,1)*255; lo=Image.fromarray(np.dstack([np.full(al.shape+(3,),14),al]).astype('uint8'),'RGBA'); LOGO=png(lo.crop(lo.getchannel('A').getbbox()).resize((720,round(720*.47)),Image.LANCZOS) if 0 else lo.crop(lo.getchannel('A').getbbox()))
w=Image.open(B/'loghi/BK_wordmark-principale_nero.png').convert('RGBA').crop((0,0,2400,640)); w.thumbnail((1600,1600)); WM=png(w)
FONT=b64((B/'font/SpaceMono-Bold.ttf').read_bytes(),'font/ttf')
def zig(w,h,d=30,z=16): 
    n=round(w/d); g=[(i*w/n,h-(z if i%2 else 0)) for i in range(n,-1,-1)]
    return 'clip-path:polygon('+','.join(f'{x:.1f}px {y:.1f}px' for x,y in [(0,0),(w,0)]+g)+')'
def barre(w,h,seme=5):
    r=random.Random(seme); x=0; o=''
    while x<w: a=r.choice([4,4,8,12]); o+=f'<rect x="{x}" width="{min(a,w-x)}" height="{h}"/>'; x+=a+r.choice([4,8,8,12])
    return f'<svg width="{w}" height="{h}" shape-rendering="crispEdges" style="display:block;flex:none">{o}</svg>'
NASTRO=' <i>///</i> '.join(['in diretta su Kick','kick.com/br0kekiddz','broke kiddz','bigg dreamz','sogna oggi, paga domani',"Aprilia 41°35'N 12°39'E",'1 x live 0,00 €'])+' <i>///</i> '
nastro=lambda s:f'<div class="nas a" style="{s}"><div class="nasi">{NASTRO}{NASTRO}</div></div>'
ORA='<span class="ora"></span>'; REC='<span class="r"><span class="rec">●</span> REC</span>'
CSS=f"""@font-face{{font-family:S;src:url({FONT})}}*{{box-sizing:border-box;margin:0}}html,body{{width:1920px;height:1080px;overflow:hidden;background:transparent}}
body{{color:#0E0E0E;font:700 30px/1.25 S;position:relative}}.a{{position:absolute}}.c{{background:#E4DFCA}}.r,i{{color:#D02F36;font-style:normal}}.tr{{border-top:5px dashed #0E0E0E}}
.nas{{overflow:hidden;white-space:pre}}.nasi{{display:inline-block;will-change:transform}}.riga{{display:flex;justify-content:space-between;white-space:nowrap}}.bar{{overflow:hidden;display:flex}}"""
# --- 1: camera 1728x972 in alto a sinistra, zaza cam 463x262 in basso a sinistra (le misure della cornice YouTube)
L1=f'''<div id="giu" class="a c" style="left:0;top:972px;width:1920px;height:108px"><div class="a tr" style="left:0;right:0;top:9px;border-top-width:4px"></div>{nastro("left:0;top:28px;width:1716px;font-size:46px;line-height:64px")}</div>
<div id="des" class="a c" style="left:1728px;top:0;width:192px;height:1080px"><img class="a" src="{LOGO}" style="left:20px;top:38px;width:152px"><div class="a tr" style="left:18px;right:18px;top:134px;border-top-width:4px"></div>
<img class="a" src="{WM}" style="left:168px;top:160px;width:600px;transform:rotate(90deg);transform-origin:0 0"><div class="a tr" style="left:18px;right:18px;top:786px;border-top-width:4px"></div>
<div class="a bar" style="left:22px;top:812px;width:148px;height:110px"><div class="sb" style="display:flex">{barre(400,110)}{barre(400,110)}</div></div><div class="a" style="left:0;right:0;top:958px;text-align:center;font-size:34px">{REC}</div><div class="a" style="left:0;right:0;top:1006px;text-align:center;font-size:32px;letter-spacing:-.04em">{ORA}</div></div>
<div id="zaz" class="a" style="left:0;top:666px;width:470px;height:306px;overflow:hidden"><div id="zz" class="a" style="inset:0"><div class="a" style="left:0;top:44px;width:463px;height:262px;border:6px solid #E4DFCA;border-left:0;border-bottom:0"></div><div class="a c" style="left:0;top:0;padding:4px 18px 3px 22px;font-size:28px">ZAZA CAM <span class="r rec">●</span></div></div></div>'''
# --- 2: zaza cam a tutto schermo, camera 480x270 in basso a destra
L2=f'''<div id="su" class="a c" style="left:0;top:0;width:1920px;height:112px;{zig(1920,112)}"></div><div id="su2" class="a" style="left:0;top:0;width:1920px;height:112px;font-size:58px;letter-spacing:-.03em;line-height:84px">
<div class="a" style="left:60px;top:2px">ZAZA CAM</div><div class="a" style="left:420px;top:2px">{REC}</div><img class="a" src="{LOGO}" style="left:867px;top:7px;width:186px"><div class="a" style="right:60px;top:2px;white-space:pre"><span class="data"></span> {ORA}</div></div>
<div id="ps" class="a c" style="left:60px;bottom:52px;font-size:76px;letter-spacing:-.05em;padding:0 26px;line-height:1.3;white-space:nowrap">pace dei sensi</div>
<div id="cam" class="a" style="left:1364px;top:722px;width:512px;height:318px"><div class="a" style="inset:0;border:16px solid #E4DFCA;border-top-width:32px;border-top-color:transparent"></div><div class="a c" style="left:0;top:-16px;width:512px;height:48px;padding:5px 18px 0;font-size:28px"><div class="riga"><span>broke kiddz</span><span>in diretta</span></div></div></div>'''
# --- 3: due camere 900x506
def buco(x): return f'M{x} 210h900v506h-900z'
L3=f'''<div id="fg" class="a" style="inset:0"><div class="a c" style="inset:0;clip-path:path(evenodd,'M0 0H1920V1080H0Z{buco(40)}{buco(980)}')"></div>
<div class="a" style="left:34px;top:204px;width:912px;height:518px;border:6px solid #0E0E0E"></div><div class="a" style="left:974px;top:204px;width:912px;height:518px;border:6px solid #0E0E0E"></div>
<img class="a" src="{LOGO}" style="left:40px;top:28px;width:316px"><div class="a" style="left:980px;width:900px;top:26px;font-size:40px;line-height:56px"><div class="riga"><span>in diretta su Kick</span>{REC}</div><div class="riga"><span class="data"></span>{ORA}</div><div class="tr" style="margin-top:12px"></div></div>
<div class="a bar" style="left:400px;top:38px;width:540px;height:126px"><div class="sb" style="display:flex">{barre(800,126,7)}{barre(800,126,7)}</div></div>
<div class="a riga" style="left:40px;width:900px;top:732px;font-size:38px"><span>1 x camera</span><span>0,00 €</span></div><div class="a riga" style="left:980px;width:900px;top:732px;font-size:38px"><span>1 x ZAZA CAM</span><span>0,00 €</span></div>
<div class="a tr" style="left:40px;right:40px;top:796px"></div><img class="a" src="{WM}" style="left:40px;top:822px;width:506px"><div class="a tr" style="left:0;right:0;top:978px;border-top-width:4px"></div>
<div class="a" style="left:600px;right:40px;top:826px;font-size:104px;line-height:130px;letter-spacing:-.06em;white-space:nowrap">kick.com/<span class="r">br0kekiddz</span></div>{nastro("left:0;top:994px;width:1920px;font-size:46px;line-height:64px")}</div>'''
# --- 4 e 5: solo zaza cam, senza il resto
L4=f'''<div class="a" style="left:0;top:738px;width:524px;height:342px;overflow:hidden"><div id="zz" class="a" style="inset:0"><div class="a" style="left:0;top:46px;width:522px;height:296px;border:6px solid #E4DFCA;border-left:0;border-bottom:0"></div><div class="a c" style="left:0;top:0;padding:4px 20px 4px 24px;font-size:31px">ZAZA CAM <span class="r rec">●</span></div></div></div>'''
L5=f'''<div id="su" class="a c" style="left:0;top:48px;padding:6px 30px 6px 48px;font-size:52px;letter-spacing:-.03em">ZAZA CAM <span class="r rec">●</span></div>'''
# --- 6 e 7: la composizione delle loro scene non si tocca, lo scontrino riempie solo la giunzione (misure prese dalle foto di OBS)
def denti(w,h,vert,d=30,z=9):
    L_=h if vert else w; S_=w if vert else h; n=round(L_/d/2)*2; q=[(i*L_/n,z if i%2 else 0) for i in range(n+1)]+[(i*L_/n,S_-(z if i%2 else 0)) for i in range(n,-1,-1)]
    return 'clip-path:polygon('+','.join(f'{b:.1f}px {a:.1f}px' if vert else f'{a:.1f}px {b:.1f}px' for a,b in q)+')'
CX,CW_=768,112      # giunzione camera/FL al 40% della larghezza
def verticale(w,da,a,px):   # nastro che scorre in verticale dentro una striscia larga w
    return f'<div class="nas a" style="left:{w}px;top:{da}px;width:{a-da}px;height:{w}px;line-height:{w}px;font-size:{px}px;transform:rotate(90deg);transform-origin:0 0"><div class="nasi">{NASTRO}{NASTRO}</div></div>'
L6=f'''<div class="a" style="left:{CX-CW_//2}px;top:0;width:{CW_}px;height:1080px"><div id="fg" class="a" style="inset:0"><div class="a c" style="inset:0;{denti(CW_,1080,True)}"></div>
<img class="a" src="{LOGO}" style="left:13px;top:24px;width:86px"><div class="a tr" style="left:14px;right:14px;top:84px;border-top-width:4px"></div>{verticale(CW_,100,958,50)}
<div class="a tr" style="left:14px;right:14px;top:972px;border-top-width:4px"></div><div class="a" style="left:0;right:0;top:990px;text-align:center;font-size:25px;line-height:32px">{REC}<br><span style="font-size:19px;letter-spacing:-.05em">{ORA}</span></div></div></div>'''
QX,QY,QW=1259,462,84     # angolo in alto a sinistra della camera piccola
ax,ay=QX-QW//2,QY-QW//2
L7=f'''<div class="a" style="left:{ax}px;top:{ay}px;width:{1920-ax}px;height:{1080-ay}px;overflow:hidden">
<div id="ov" class="a" style="inset:0"><div class="a c" style="left:{QW//2}px;top:0;width:{1920-ax-QW//2}px;height:{QW}px;{denti(1920-ax-QW//2,QW,False)}"></div><div class="nas a" style="left:{QW+6}px;right:0;top:0;height:{QW}px;line-height:{QW}px;font-size:40px"><div class="nasi">{NASTRO}{NASTRO}</div></div></div>
<div id="vv" class="a" style="inset:0"><div class="a c" style="left:0;top:{QW//2}px;width:{QW}px;height:{1080-ay-QW//2}px;{denti(QW,1080-ay-QW//2,True)}"></div>{verticale(QW,QW+6,1080-ay,40)}</div>
<div class="a c" style="left:0;top:0;width:{QW}px;height:{QW}px"><img class="a" src="{LOGO}" style="left:7px;top:8px;width:70px"><div class="a" style="left:0;right:0;top:44px;text-align:center;font-size:20px;letter-spacing:-.04em">{REC}</div></div></div>'''
# --- 8: camera intera, striscia sottile in basso strappata sopra
L8=f'''<div class="a" style="left:0;top:984px;width:1920px;height:96px;overflow:hidden"><div id="giu" class="a" style="inset:0"><div class="a c" style="inset:0;{denti(1920,105,False)}"></div>
<img class="a" src="{LOGO}" style="left:36px;top:20px;width:134px"><div class="a" style="left:196px;top:20px;height:64px;border-left:4px dashed #0E0E0E"></div>{nastro("left:216px;top:18px;width:1246px;font-size:46px;line-height:68px")}
<div class="a" style="left:1484px;top:20px;height:64px;border-left:4px dashed #0E0E0E"></div><div class="a riga" style="left:1512px;width:372px;top:18px;font-size:42px;line-height:68px;letter-spacing:-.03em">{REC}{ORA}</div></div></div>'''
# --- personaggio: fonte a parte, una animazione a caso ogni 10 minuti circa (anima_stella.py)
sw=lambda n:b64((D/f'stella_{n}.webp').read_bytes(),'image/webp')
PG=f'''<div class="a" style="left:0;top:500px;width:600px;height:580px;overflow:hidden"><div id="sc" class="a c" style="left:0;top:398px;width:576px;height:182px"><img class="a" src="{LOGO}" style="left:26px;top:22px;width:150px">
<div class="a" style="left:26px;top:94px;font-size:32px;line-height:36px;letter-spacing:-.04em">sogna oggi,<br><span class="r">paga domani</span></div><div class="a bar" style="left:500px;top:24px;width:52px;height:130px">{barre(52,130,7)}</div></div>
<div class="a pg" id="lecca" style="background-image:url({sw('lecca')})"></div><div class="a pg" id="bandiera" style="background-image:url({sw('bandiera')})"></div></div>'''
CSS+='.pg{left:6px;top:0;width:576px;height:562px;visibility:hidden}'
JSP='''const MINUTI=10, SCARTO=2;   // ogni quanti minuti compare, piu' o meno quanti
const A={lecca:[80,9],bandiera:[60,8]},DURA=10,$=s=>document.querySelector(s),lim=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sc=(t,d)=>Math.round(lim(t/d)*d*10)/(d*10);
function pg(tipo,t){const su=(a,b)=>sc(t-a,.4)*(1-sc(t-b,.4));$('#sc').style.transform=`translateY(${Math.round(184*(1-su(0,DURA-.4)))}px)`;
 for(const n in A){const e=$('#'+n),[N,C]=A[n];if(n!=tipo||t<.3||t>DURA){e.style.visibility='hidden';continue}let f=Math.floor((t-.8)*10+1e-6);f=f<0?0:n=='lecca'?Math.min(f,N-1):f%N;
  e.style.visibility='visible';e.style.backgroundPosition=`${-(f%C)*576}px ${-Math.floor(f/C)*562}px`;e.style.transform=`translateY(${Math.round(582*(1-su(.3,DURA-.8)))}px)`}}
pg('',99);
if(!window.PROVA){let attiva=0;const attesa=()=>(MINUTI+(Math.random()*2-1)*SCARTO)*60000;
 function parti(tipo){if(attiva)return;attiva=1;const t0=performance.now();(function g(){const t=(performance.now()-t0)/1000;pg(tipo,t);if(t<DURA)requestAnimationFrame(g);else{attiva=0;pg('',99)}})()}
 const caso=()=>Math.random()<.5?'lecca':'bandiera';let pross=Date.now()+attesa();setInterval(()=>{if(Date.now()>=pross){pross=Date.now()+attesa();parti(caso())}},1000);
 let n=0;document.addEventListener('click',()=>parti(['lecca','bandiera'][n++%2]))}'''   # clic (Interagisci in OBS) = prova subito
JS="""const q=s=>document.querySelectorAll(s),$=s=>document.querySelector(s),lim=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),z=v=>String(v).padStart(2,'0');
const carta=(t,d)=>{const n=Math.round(d*10),p=lim(t/d)*n,i=Math.floor(p);return lim((i+lim((p-i)*1.5))/n)},mv=(s,f)=>{const e=$(s);if(e)e.style.transform=f};
function vai(t,ms){const d=new Date(ms),o=[d.getHours(),d.getMinutes(),d.getSeconds()].map(z).join(':'),g=[z(d.getDate()),z(d.getMonth()+1),d.getFullYear()].join('.');
 q('.ora').forEach(e=>{if(e.textContent!=o)e.textContent=o});q('.data').forEach(e=>{if(e.textContent!=g)e.textContent=g});q('.rec').forEach(e=>e.style.opacity=t%1<.6?1:0);
 q('.nasi').forEach(e=>{const w=e._w||(e._w=e.offsetWidth/2);e.style.transform=`translateX(${-(t*110%w)}px)`});
 q('.sb').forEach(e=>{const w=e.offsetWidth/2;e.style.transform=`translateX(${-(carta(t%2,.4)+Math.floor(t/2))*40%w}px)`});
 mv('#giu',`translateX(${Math.round(-1920*(1-carta(t-.1,.6)))}px)`);mv('#des',`translateY(${Math.round(-1080*(1-carta(t-.1,.6)))}px)`);mv('#zz',`translateY(${Math.round(310*(1-carta(t-.6,.4)))}px)`);
 const s=`translateY(${Math.round(-130*(1-carta(t-.1,.3)))}px)`;mv('#su',s);mv('#su2',s);mv('#cam',`translateY(${Math.round(380*(1-carta(t-.4,.4)))}px)`);mv('#ov',`translateX(${Math.round(710*(1-carta(t-.1,.5)))}px)`);mv('#vv',`translateY(${Math.round(670*(1-carta(t-.1,.5)))}px)`);mv('#fg',`translateY(${Math.round(-1080*(1-carta(t,.5)))}px)`);
 const p=$('#ps');if(p){const c=t%16,a=Math.ceil(lim((c-1)/.35)*7)/7,b=Math.ceil(lim((c-9)/.35)*7)/7;p.style.clipPath=`inset(0 ${100*(1-a)}% 0 ${100*b}%)`}}
if(!window.PROVA)document.fonts.ready.then(()=>{const t0=performance.now();(function g(){vai((performance.now()-t0)/1000,Date.now());requestAnimationFrame(g)})()})"""
T={'1':('1_camera_con_zaza_cam',L1,(0,0,1728,972),(0,710,463,262)),'2':('2_zaza_cam_grande',L2,(1380,754,480,270),(0,0,1920,1080)),'3':('3_due_camere',L3,(40,210,900,506),(980,210,900,506)),
 '4':('4_solo_zaza_cam_riquadro',L4,(0,0,1920,1080),(0,790,516,290)),'5':('5_solo_zaza_cam_intera',L5,None,(0,0,1920,1080)),
 '6':('6_studio_camera_e_FL',L6,(0,0,768,1080),(768,0,1152,1080)),
 '7':('7_schermo_intero_camera_piccola',L7,(1259,462,662,618),(0,0,1920,1080)),
 '8':('8_fullcamera',L8,(0,0,1920,1080),None)}
pag=lambda n,prova='':f'<!doctype html><html lang="it"><meta charset="utf-8"><title>{n}</title><style>{CSS}</style><body>{[x[1] for x in T.values() if x[0]==n][0]}<script>{prova}{JS}</script></body></html>'
pagP=lambda prova='':f'<!doctype html><html lang="it"><meta charset="utf-8"><title>personaggio</title><style>{CSS}</style><body>{PG}<script>{prova}{JSP}</script></body></html>'
if len(sys.argv)<2:
    (D/'personaggio_ogni_10_minuti.html').write_text(pagP())
    for n,*_ in T.values(): (D/f'{n}.html').write_text(pag(n))
else:
    from playwright.sync_api import sync_playwright
    n,_,c1,c2=T[sys.argv[2]]; v1,v2,out=sys.argv[3:6]; f=D/f'_{n}.html'; f.write_text(pag(n,'window.PROVA=1;')); DUR=4 if c1 is None else 6; FPS=30; c1=c1 or (0,0,1920,1080); c2=c2 or (0,0,2,2)
    sc=lambda i,c,o:f"[{i}:v]scale={c[2]}:{c[3]}:force_original_aspect_ratio=increase,crop={c[2]}:{c[3]},fps={FPS},setsar=1[{o}]"
    giro=[('a',c1),('b',c2)] if sys.argv[2] not in '27' else [('b',c2),('a',c1)]
    fc=';'.join([f'color=black:1920x1080:r={FPS}:d={DUR}[k]',sc(0,c1,'a'),sc(1,c2,'b'),f"[k][{giro[0][0]}]overlay={giro[0][1][0]}:{giro[0][1][1]}[x]",f"[x][{giro[1][0]}]overlay={giro[1][1][0]}:{giro[1][1][1]}[y]",'[y][2:v]overlay=format=auto,format=yuv420p[o]'])
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-stream_loop','-1','-i',v1,'-stream_loop','-1','-i',v2,'-f','image2pipe','-c:v','png','-r',str(FPS),'-i','-','-filter_complex',fc,'-map','[o]','-t',str(DUR),'-c:v','libx264','-crf','19','-preset','veryfast',out],stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg=b.new_page(viewport={'width':1920,'height':1080}); pg.goto(f'file://{f}'); pg.evaluate('document.fonts.ready.then(()=>1)')
        for i in range(DUR*FPS): pg.evaluate(f'vai({i/FPS},new Date(2027,0,2,21,30,0).getTime()+{i*1000//FPS})'); ff.stdin.write(pg.screenshot(omit_background=True))
        b.close()
    ff.stdin.close(); ff.wait(); f.unlink()
