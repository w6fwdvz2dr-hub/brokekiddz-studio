"""Animazioni della direzione A · SCONTRINO: ogni pezzo diventa un .mov con trasparenza (30 fps, la carta avanza a scatti).
Si usa da applica.py. Ogni pezzo e' (html, durata, js) e il js definisce vai(t) in secondi."""
import os, subprocess
from fermi import *
FPS = 30
JS = """
const $=s=>document.querySelector(s), lim=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
// avanzamento carta: 10 scatti al secondo, 2/3 movimento e 1/3 fermo
const carta=(t,d)=>{const n=Math.round(d*10),p=lim(t/d)*n,i=Math.floor(p);return lim((i+lim((p-i)*1.5))/n)};
const via=p=>p*p*p;
"""
def taglio(y, su, h=1080):
    "meta' di un foglio strappato a y, denti combacianti"
    d, z = 30, 18; n = 64; m = [(i*d, y + (z if i % 2 else 0)) for i in range(n+1)]
    pt = [(0, -10), (1920, -10)] + m[::-1] if su else m + [(1920, h+10), (0, h+10)]
    return "clip-path:polygon(" + ",".join(f"{x}px {yy}px" for x, yy in pt) + ")"

def apertura(titolo, foto, su=-236, largo=1920, **_):
    h = f'''<div id="buio" class="f" style="background:#0E0E0E"></div><div id="foglio" class="f">
    <div id="sopra" class="f"><div class="f carta" style="{taglio(560, True)}"><img class="trm" src="{img(foto)}" style="width:{largo}px;left:0;top:{su}px">
      <div class="a carta" style="right:0;top:0;width:620px;height:330px;padding:44px 48px 0;{zig(620,330,30,18,su=False)}"><img src="{LOGO}nero.png" style="width:250px;display:block;margin-bottom:34px">
      <div class="tr" style="padding-top:16px;font-size:30px"><div class="riga"><span>capodanno</span><span>31.12.2026</span></div><div class="riga"><span>in diretta su Kick</span><span class="r">BKBD</span></div></div></div></div></div>
    <div id="sotto" class="f"><div class="f carta" style="{taglio(560, False)}"><div class="a alto" data-w="1990" data-h="560" style="left:-36px;top:600px;font-size:300px;color:#0E0E0E">{titolo}</div></div></div></div>'''
    return h, 2.5, """function vai(t){const s=via(lim((t-2.05)/.4));$('#buio').style.display=t<2.05?'block':'none';
      $('#foglio').style.transform=`translateY(${Math.round(1100*(1-carta(t-.05,.9)))}px)`;
      $('#sopra').style.transform=`translateY(${-620*s}px)`;$('#sotto').style.transform=`translateY(${560*s}px)`}"""
def capitolo(n, titolo, foto="scale2_r", **_):
    return f'<div id="c" class="f">{a3(n, titolo, foto)}</div>', 2.2, """function vai(t){const e=via(lim((t-1.9)/.28));
      $('#c').style.transform=`translateY(${Math.round(-1100*(1-carta(t,.4))-1100*e)}px)`}"""
def nome(voce, dur=3.2, **_):
    w = round(len(voce)*.565*120+96)
    return f'''<div class="a" style="left:430px;top:0;width:1170px;height:900px;overflow:hidden"><div id="n" class="a" style="left:0;top:0;width:{w}px;height:900px;transform-origin:{w}px 890px">{nome_a(voce, 0, 690)}</div></div>''', dur, f"""function vai(t){{const e=via(lim((t-{dur-.35})/.35));
      $('#n').style.transform=`translate(${{Math.round(-{w}*(1-carta(t,.3)))}}px,${{260*e}}px) rotate(${{5*e}}deg)`}}"""
def frase(righe, dur, **_):
    "righe = [[testo, forte], ...]: si stampa sulla carta sotto, da sinistra"
    o = "".join(f'<span style="{"background:#D02F36;color:#F3EFE6;padding:0 22px" if f else ""}">{t}</span>' for t, f in righe)
    return f'''<div class="a carta" style="left:0;top:918px;width:1596px;height:162px;overflow:hidden"><div id="s" class="a alto" data-w="1530" data-max="118" data-k="1.25" style="left:34px;top:12px;color:#0E0E0E;font-size:118px;display:flex;gap:34px">{o}</div></div>''', dur, """function vai(t){
      const p=Math.ceil(lim(t/.3)*9)/9;$('#s').style.clipPath=`inset(-20px ${100*(1-p)}% -20px -10px)`}"""
def chiusura(altro, foto, dur=6, **_):
    return f'<div id="c" class="f">{a6(altro, foto)}</div>', dur, "function vai(t){$('#c').style.transform=`translateY(${Math.round(1100*(1-carta(t,.9)))}px)`}"
def zaza(dur, ora, lento=.5, **_):
    "striscia, orologio vero della live e REC; ora = secondi del giorno"
    return f'''<div class="a carta" style="left:0;top:0;width:1920px;height:104px;{zig(1920,104,30,16,su=False)}"></div>
    <div class="a" style="left:60px;top:8px;color:#0E0E0E;font-size:58px;letter-spacing:-.03em">ZAZA CAM</div><div class="a r" style="left:420px;top:8px;font-size:58px"><span id="rec">●</span> REC</div>
    <div id="o" class="a" style="right:60px;top:8px;color:#0E0E0E;font-size:58px;letter-spacing:-.03em"></div>
    <div id="p" class="a" style="left:60px;bottom:52px;font-size:76px;letter-spacing:-.05em;background:#E4DFCA;color:#0E0E0E;padding:0 26px;line-height:1.3">pace dei sensi</div>{logo("crema",170,dx=70,dy=70)}''', dur, f"""function vai(t){{
      const x={ora}+t*{lento},z=(v,n=2)=>String(Math.floor(v)).padStart(n,'0');$('#o').textContent=`31.12.2026 ${{z(x/3600)}}:${{z(x/60%60)}}:${{z(x%60)}}.${{z(x*100%100)}}`;
      $('#rec').style.opacity=t%1<.6?1:0;const p=Math.ceil(lim((t-.5)/.35)*7)/7;$('#p').style.clipPath=`inset(0 ${{100*(1-p)}}% 0 0)`}}"""
TIPI = dict(apertura=apertura, capitolo=capitolo, nome=nome, frase=frase, chiusura=chiusura, zaza=zaza)

def cornice(titolo, out):
    "cornice fissa con la finestra trasparente 1600x900"
    import re as _r
    h = a2(titolo); h = _r.sub(r'<img class="a" src="[^"]*" style="left:0;top:0;width:1600px;height:900px">', "", h).replace(GR, "")
    _scatta(h, out)
def _pagina(pg, h, js=""):
    f = f"{W}/_p{os.getpid()}.html"; open(f, "w").write(f"<!doctype html><meta charset=utf-8><style>{CSS}\nbody{{background:transparent!important}}</style><body>{h}<script>{JS}{js}</script></body>")
    pg.goto("file://" + f); pg.evaluate(ADATTA); os.remove(f)
def _scatta(h, out):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1920, "height": 1080}); _pagina(pg, h); pg.screenshot(path=out, omit_background=True); b.close()
def rendi(tipo, out, **par):
    h, dur, js = TIPI[tipo](**par)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "png", "-r", str(FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1920, "height": 1080}); _pagina(pg, h, js)
        prima = stato = None
        for i in range(round(dur*FPS)):
            pg.evaluate(f"vai({i/FPS})"); s = pg.evaluate("[...document.querySelectorAll('[id]')].map(e=>e.style.cssText+(e.id=='o'?e.textContent:'')).join()")
            if s != stato: prima, stato = pg.screenshot(omit_background=True), s       # i fermi non si riscattano
            ff.stdin.write(prima)
        b.close()
    ff.stdin.close()
    if ff.wait(): raise SystemExit(f"errore su {out}")
