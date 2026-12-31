import json
B='/tmp/claude-0/s/722618257427/scratchpad/';d=json.load(open(B+'c1/dati.json'));TOT=d['tot'];N=len(d['g'])
h=[];js=[]
for i,g in enumerate(d['g']):
    s=max(0,g['w'][0][1]-(.06 if g['w'][0][1]>.1 else 0));e=min(g['e'],TOT)
    if i+1<N:e=min(e,max(0,d['g'][i+1]['w'][0][1]-.06))
    big=g['k']=='p';lines=[]
    rows=[]
    for j,(x,t) in enumerate(g['w']):
        if x[0]=='+':rows[-1].append((j,x[1:]))
        else:rows.append([(j,x)])
    cap=215 if len(rows)<=2 else 150
    for r in rows:
        L=len(' '.join(x for _,x in r));fs=min(cap if big else min(cap,150),int((860 if big else 780)/(L*.45)))
        lines.append('<div class="r">'+' '.join(f'<span class="w" id="g{i}w{j}" style="font-size:{fs}px">{x}</span>' for j,x in r)+'</div>')
    h.append(f'<div id="g{i}" class="clip g" data-start="{s:.3f}" data-duration="{e-s:.3f}" data-track-index="2"><div class="b" id="b{i}">'+''.join(lines)+'</div></div>')
    side=1 if i%2 else -1
    js.append(f'tl.fromTo("#b{i}",{{rotationY:{side*(22 if big else 16)},rotationX:{8 if big else 5},z:0}},{{rotationY:{-side*(12 if big else 9)},rotationX:-4,z:{45 if big else 25},duration:{e-s:.3f},ease:"none"}},{s:.3f});')
    for j,(x,t) in enumerate(g['w']):
        t0=max(s,t-.05)
        fr='{z:-1500,rotationX:-35,rotationZ:%d,opacity:0}'%(side*(8 if j%2 else -8)) if big else '{z:-260,y:70,rotationX:-95,opacity:0}'
        dur=.26 if big else .22
        js.append(f'tl.fromTo("#g{i}w{j}",{fr},{{z:0,y:0,rotationX:0,rotationZ:0,opacity:1,duration:{dur},ease:"{"back.out(1.5)" if big else "power3.out"}"}},{t0:.3f});')
        js.append(f'tl.set("#g{i}w{j}",{{color:"#D02F36"}},{t0:.3f});')
        if j+1<len(g['w']):js.append(f'tl.set("#g{i}w{j}",{{color:"#F3EFE6"}},{max(s,g["w"][j+1][1]-.05):.3f});')
    # uscita: la pagina si ribalta via
    if e-g['w'][-1][1]>.42:js.append(f'tl.fromTo("#g{i} .r",{{rotationX:0,opacity:1}},{{rotationX:80,opacity:0,duration:.12,ease:"power2.in",immediateRender:false}},{e-.12:.3f});')
sg=d['song']
html=f'''<!doctype html>
<html lang="it"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:"Anton";src:url("assets/fonts/Anton-Regular.ttf")}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#0E0E0E}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0E0E0E;perspective:1500px}}
#logo{{position:absolute;left:450px;top:110px;width:180px;z-index:3}}
#panel{{position:absolute;left:0;top:300px;width:1080px;height:1240px;z-index:1;overflow:hidden}}
#panel video{{width:1080px;height:1240px;display:block}}
#shade{{position:absolute;left:0;right:0;bottom:0;height:620px;background:linear-gradient(to top,rgba(14,14,14,.82),rgba(14,14,14,0))}}
.g{{position:absolute;left:0;top:900px;width:1000px;height:480px;z-index:5;perspective:900px;perspective-origin:50% 40%}}
.b{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;transform-style:preserve-3d}}
.r{{transform-style:preserve-3d;line-height:1.12;text-align:center}}
.w+.w{{margin-left:.24em}}
.w{{display:inline-block;font-family:"Anton";color:#F3EFE6;white-space:nowrap;text-shadow:0 5px 0 #0E0E0E,0 0 22px rgba(14,14,14,.75)}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOT}" data-width="1080" data-height="1920">
<div id="panel"><video id="v" class="clip" src="assets/video.mp4" muted playsinline data-start="0" data-duration="{TOT}" data-track-index="0"></video><div id="shade"></div></div>
<img id="logo" src="assets/BK_B-stella_crema.png" alt=""/>
<audio id="a" src="assets/audio.wav" data-start="0" data-duration="{TOT}" data-track-index="1"></audio>
{chr(10).join(h)}
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
// il pannello si gira quando parte la canzone finita
tl.fromTo("#panel",{{rotationY:0,z:0}},{{rotationY:-88,z:-300,duration:.2,ease:"power2.in"}},{sg-.2:.3f});
tl.fromTo("#panel",{{rotationY:88,z:-300}},{{rotationY:0,z:0,duration:.34,ease:"back.out(1.3)",immediateRender:false}},{sg:.3f});
window.__timelines["main"]=tl;
</script></body></html>'''
open(B+'clip1/index.html','w').write(html)
