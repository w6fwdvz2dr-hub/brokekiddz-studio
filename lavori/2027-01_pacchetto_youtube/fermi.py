"""Passo 1: immagini ferme delle due direzioni. Uso: python3 fermi.py <cartella_lavoro> <uscita> [pezzi...]
A = SCONTRINO (carta termica)   B = SFONDATA (la stella del B* buca lo schermo)"""
import os, sys, re
from playwright.sync_api import sync_playwright
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.abspath(f"{QUI}/../..")
W = os.path.abspath(sys.argv[1] if __name__ == "__main__" else os.environ.get("LAVORO", "."))
LOGO = f"file://{RADICE}/brand/loghi/BK_B-stella_"
F = f"file://{RADICE}/brand/font/"
STELLA = re.search(r' d="([^"]+)"', open(f"{QUI}/grafica/stella.svg").read()).group(1)   # viewBox 685.17x564
VOCI = {"dearwave": "#E9F51B", "Skunk": "#C96CE8", "DEBBO": "#D02F36"}
img = lambda n: f"file://{W}/{n}.png"

CSS = f"""
@font-face{{font-family:U;src:url({F}Unbounded-VF.ttf);font-weight:200 900}}
@font-face{{font-family:S;src:url({F}SpaceMono-Bold.ttf);font-weight:700}}
@font-face{{font-family:S;src:url({F}SpaceMono-Regular.ttf);font-weight:400}}
@font-face{{font-family:C;src:url({F}Cinzel-VF.ttf);font-weight:400 900}}
*{{box-sizing:border-box;margin:0}} body{{width:1920px;height:1080px;overflow:hidden;background:#0E0E0E;color:#F3EFE6;font:700 30px/1.25 S;position:relative}}
.a{{position:absolute}} .f{{position:absolute;inset:0;width:1920px;height:1080px}} .live{{position:absolute;inset:0;width:1920px;height:1080px;image-rendering:auto}}
.grana{{position:absolute;inset:0;background:url(file://{QUI}/grafica/grana.png)}}
.carta{{background:#E4DFCA;color:#0E0E0E}} .r{{color:#D02F36}} .u{{font-family:U;font-weight:700;letter-spacing:-.045em;line-height:.9}}
.alto{{display:inline-block;transform-origin:0 0;white-space:nowrap;letter-spacing:-.06em;line-height:1}}
.riga{{display:flex;justify-content:space-between;white-space:nowrap}} .tr{{border-top:5px dashed #0E0E0E}}
.trm{{position:absolute;image-rendering:pixelated}}
"""
def logo(c, w, x=None, y=None, dx=None, dy=None):
    p = (f"left:{x}px;" if x is not None else f"right:{dx}px;") + (f"top:{y}px" if y is not None else f"bottom:{dy}px")
    return f'<img class="a" src="{LOGO}{c}.png" style="width:{w}px;{p}">'
def alto(t, px, x, y, k=1.9, col="#0E0E0E", extra=""):
    "carattere a doppia altezza delle stampanti termiche"
    return f'<div class="a alto" style="left:{x}px;top:{y}px;font-size:{px}px;transform:scaleY({k});color:{col};{extra}">{t}</div>'
def strappo(w, d=18, h=14, su=True):
    n = round(w / d); pt = [f"{i*w/n:.1f}px {h if i % 2 else 0}px" for i in range(n + 1)]
    return pt
def zig(w, h, d=22, z=14, su=True, giu=True):
    "bordo a denti dello scontrino, come clip-path"
    n = round(w / d); s = [(i*w/n, (z if i % 2 else 0) if su else 0) for i in range(n+1)]
    g = [(i*w/n, h-(z if i % 2 else 0) if giu else h) for i in range(n, -1, -1)]
    return "clip-path:polygon(" + ",".join(f"{x:.1f}px {y:.1f}px" for x, y in s+g) + ")"
def barre(w, h, seme=5, col="#0E0E0E"):
    import random; r = random.Random(seme); x = 0; o = ""
    while x < w:
        a = r.choice([4, 4, 8, 12]); o += f'<rect x="{x}" width="{min(a, w-x)}" height="{h}" fill="{col}"/>'; x += a + r.choice([4, 8, 8, 12])
    return f'<svg width="{w}" height="{h}" shape-rendering="crispEdges">{o}</svg>'
def minicam(col, et):
    "bordo ed etichetta della minicam: 343x194 a 0,526 nella live, x1,5"
    return f'<div class="a" style="left:0;top:783px;width:521px;height:297px;border:6px solid {col};border-left:0;border-bottom:0"></div>{et}'
def breccia(src, x, y, w, pid, sx=0, sy=0, z=1):
    s = w / 685.17
    return f'''<svg class="f" viewBox="0 0 1920 1080"><defs><clipPath id="{pid}"><path transform="translate({x} {y}) scale({s})" d="{STELLA}"/></clipPath></defs>
    <image href="{src}" x="{sx}" y="{sy}" width="{1920*z}" height="{1080*z}" clip-path="url(#{pid})"/></svg>'''
def stella(x, y, w, col):
    return f'<svg class="f" viewBox="0 0 1920 1080"><path transform="translate({x} {y}) scale({w/685.17})" d="{STELLA}" fill="{col}"/></svg>'
GR = '<div class="grana"></div>'

# ---------------------------------------------------------------- A · SCONTRINO
def a1(t="LA PORTA", foto="scale_r", su=-236, largo=1920):
    return f'''<div class="f carta">
    <img class="trm" src="{img(foto)}" style="width:{largo}px;left:0;top:{su}px">
    <div class="a carta" style="left:0;right:0;bottom:0;height:520px;{zig(1920,520,30,18,giu=False)}"></div>
    <div class="a alto" data-w="1990" data-h="560" style="left:-36px;top:600px;font-size:300px;color:#0E0E0E">{t}</div>
    <div class="a carta" style="right:0;top:0;width:620px;height:330px;padding:44px 48px 0;{zig(620,330,30,18,su=False)}">
      <img src="{LOGO}nero.png" style="width:250px;display:block;margin-bottom:34px"><div class="tr" style="padding-top:16px;font-size:30px"><div class="riga"><span>capodanno</span><span>31.12.2026</span></div><div class="riga"><span>in diretta su Kick</span><span class="r">BKBD</span></div></div></div></div>'''
# misure della cornice: live 1728x972 (1,35x), carta 192 a destra e 108 sotto; minicam 343x194 -> 463x262
LW, LH, CW, CH = 1728, 972, 463, 262
def cam_a():
    return f'''<div class="a" style="left:0;top:{LH-CH}px;width:{CW}px;height:{CH}px;border:5px solid #E4DFCA;border-left:0;border-bottom:0"></div>
    <div class="a carta" style="left:0;top:{LH-CH-44}px;padding:4px 18px 3px 22px;font-size:28px">ZAZA CAM</div>'''
def frase_a(righe, extra=""):
    o = "".join(f'<span style="{"background:#D02F36;color:#F3EFE6;padding:0 16px" if f else ""}">{t}</span>' for t, f in righe)
    return f'<div {extra} class="a alto" data-w="1640" data-max="70" data-k="1.22" style="left:30px;top:990px;color:#0E0E0E;font-size:70px;display:flex;gap:22px">{o}</div>'
def a2(t="LA PORTA", foto="scale2", sotto=None, cam=True):
    sotto = sotto or f'''<div class="a" style="left:30px;top:1000px;color:#0E0E0E;font-size:25px;line-height:33px">broke kiddz · capodanno in diretta<br>Civitella Roveto (AQ) 41°55'N 13°25'E</div>
    <div class="a" style="left:1290px;top:1002px">{barre(400,58)}</div>'''
    live = f'<img class="a" src="{img(foto)}" style="left:0;top:0;width:{LW}px;height:{LH}px">{GR}' if foto else ""
    return f'''{live}<div class="a carta" style="left:0;top:{LH}px;width:1920px;height:{1080-LH}px"></div><div class="a tr" style="left:0;top:{LH+8}px;width:{LW-20}px;border-top-width:4px"></div>{sotto}
    <div class="a carta" style="left:{LW}px;top:0;width:{1920-LW}px;height:1080px">{logo("nero",128,x=32,y=40)}
      <div class="a tr" style="left:18px;right:18px;top:142px;border-top-width:4px"></div>
      <div class="a" style="left:169px;top:164px;transform:rotate(90deg);transform-origin:0 0"><div class="alto" data-w="890" data-h="180" style="font-size:150px;color:#0E0E0E">{t}</div></div></div>{cam_a() if cam else ""}'''
def strisce_a():
    "telefono girato: le due fasce nere (x 0-437 e 843-1280 della live) diventano carta con il B★ tono su tono"
    k = LW/1280; sx, dx = round(437*k), round(843*k); n = 36; p = LH/n; z = 14
    ms = [(sx+(z if i % 2 else 0), i*p) for i in range(n+1)]; md = [(dx-(z if i % 2 else 0), i*p) for i in range(n+1)]
    P = lambda q: "clip-path:polygon(" + ",".join(f"{x:.1f}px {y:.1f}px" for x, y in q) + ")"
    trama = "".join(f'<img class="a" src="{LOGO}nero.png" style="width:120px;left:{x+(75 if r%2 else 0)}px;top:{20+r*108}px;opacity:.09">' for r in range(9) for x in range(-60, LW, 190))
    f = lambda q: f'<div class="a carta" style="left:0;top:0;width:{LW}px;height:{LH}px;{P(q)}">{trama}</div>'
    return f([(0,0)]+ms+[(CW,LH),(CW,LH-CH),(0,LH-CH)]) + f([(LW,0)]+md+[(LW,LH)])
def a3(n="01", t="LE SCALE", foto="scale2_r"):
    return f'''<div class="f carta" style="overflow:hidden"><img class="trm" src="{img(foto)}" style="width:1920px;left:0;top:360px">
    <div class="a" style="left:0;top:0;width:1920px;height:800px;background:#E4DFCA;{zig(1920,800,30,20,su=False)}">
    {logo("nero",230,dx=70,y=64)}
    <div class="a" style="left:76px;top:60px;color:#0E0E0E;font-size:46px">capitolo</div>
    {alto(n, 250, 66, 106, 1.0, ROSSO)}
    <div class="a tr" style="left:76px;right:70px;top:372px"></div>
    <div class="a alto" data-w="1790" data-h="430" style="left:56px;top:372px;font-size:300px;color:#0E0E0E">{t}</div></div></div>'''

def nome_a(n, x, y):
    c = VOCI[n]; tx = "#F3EFE6" if n == "DEBBO" else "#0E0E0E"; w = round(len(n)*.565*120+96)
    return f'''<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:190px;background:{c};{zig(w,190,24,14)}">{alto(n,120,44,16,1.3,tx)}</div>'''
def a4():
    return f'''{a2(foto="ringhiera")}{nome_a("dearwave",600,90)}{nome_a("Skunk",600,350)}{nome_a("DEBBO",600,610)}'''
def a5(righe, foto="vetro"):
    return a2(foto=foto, sotto=frase_a(righe))      # si stampa sulla carta sotto: non copre mai l'immagine
def a6(altro="LA PORCHETTA", foto="tavola_r"):
    return f'''<div class="f carta">
    {alto("RESTO:", 200, 60, 34, 1.0, "#D02F36")}
    {alto(altro, 270, 48, 196, 1.28)}
    <div class="a tr" style="left:70px;right:70px;top:546px"></div>
    <div class="a" style="left:70px;top:590px;width:747px;height:420px;background:#E4DFCA;border:6px solid #0E0E0E;overflow:hidden"><img class="trm" src="{img(foto)}" style="width:747px;left:-6px;top:-6px"></div>
    <div class="a" style="left:880px;right:70px;top:584px;font-size:40px;line-height:60px"><div class="riga"><span>1 x video</span><span>0,00 €</span></div><div class="riga"><span>1 x iscrizione</span><span>0,00 €</span></div></div>
    <div class="a u" style="left:880px;top:735px;font-size:128px">0,00 €</div>
    <div class="a" style="left:886px;top:872px;font:500 40px C">VALORE INESTIMABILE</div>
    {logo("nero",210,dx=70,y=60)}
    <div class="a" style="left:1600px;top:760px;width:250px;height:250px;border:6px dashed #0E0E0E;border-radius:50%"></div></div>'''
def a7(foto="tiro_s"):
    return f'''<img class="live" src="{img(foto)}">
    <div class="a carta" style="left:0;top:0;width:1920px;height:104px;{zig(1920,104,30,16,su=False)}"></div>
    <div class="a" style="left:60px;top:8px;color:#0E0E0E;font-size:58px;letter-spacing:-.03em">ZAZA CAM</div><div class="a r" style="left:420px;top:8px;font-size:58px">● REC</div>
    <div class="a" style="right:60px;top:8px;color:#0E0E0E;font-size:58px;letter-spacing:-.03em">31.12.2026 20:38:34</div>
    <div class="a" style="left:60px;bottom:52px;font-size:76px;letter-spacing:-.05em;background:#E4DFCA;color:#0E0E0E;padding:0 26px;line-height:1.3">pace dei sensi</div>{logo("crema",170,dx=70,dy=70)}'''

# ---------------------------------------------------------------- B · SFONDATA
ROSSO, NERO, CREMA = "#D02F36", "#0E0E0E", "#F3EFE6"
def b1(righe=("LA","PORTA"), foto="scale", sx=0, sy=-230, z=1.15):
    return f'''{stella(330,-170,1660,ROSSO)}{breccia(img(foto),420,-80,1500,"k",sx,sy,z)}{GR}
    <div class="a u" style="left:20px;bottom:{398 if len(righe[1])<6 else 306}px;font-size:{300 if len(righe[1])<6 else 250}px">{righe[0]}</div><div class="a u" data-w="1985" style="left:-30px;bottom:-26px;font-size:300px;white-space:nowrap">{righe[1]}</div>
    {logo("crema",230,x=70,y=70)}'''
LAME = lambda c=NERO: f'''<svg class="f" viewBox="0 0 1920 1080"><path fill="{c}" d="M0 0H1920V1080H1894L1846 132L0 8Z"/><path fill="{c}" d="M700 1080L1920 940V1080Z"/></svg>'''
def b2(t="LA PORTA", foto="scale2", cam=True, sopra=""):
    zc = f'''<div class="a" style="left:0;top:783px;width:521px;height:297px;border:6px solid {ROSSO};border-left:0;border-bottom:0"></div>
    <div class="a u" style="left:0;top:728px;background:{ROSSO};font-size:32px;padding:12px 44px 12px 26px;letter-spacing:-.02em;clip-path:polygon(0 0,100% 0,calc(100% - 26px) 100%,0 100%)">ZAZA CAM</div>''' if cam else ""
    return f'''<img class="live" src="{img(foto)}">{GR}{LAME()}{logo("crema",126,dx=34,y=32)}{zc}
    <div class="a u" style="right:36px;bottom:20px;font-size:62px">{t}</div>{sopra}'''
def b3(n="01", t="LE SCALE", foto="scale2"):
    return f'''<div class="f" style="background:{ROSSO}"></div>{stella(560,-270,1640,NERO)}{breccia(img(foto),640,-190,1500,"k",120,-60,1.1)}{GR}
    <div class="a u" style="left:-34px;top:-52px;font-size:620px">{n}</div>
    <div class="a u" data-w="1780" style="left:60px;bottom:30px;font-size:236px;white-space:nowrap">{t}</div>{logo("crema",200,dx=70,y=70)}'''
def nome_b(n, x, y):
    "il braccio lungo della stella: parte pieno col nome e finisce a punta"
    c = VOCI[n]; tx = CREMA if n == "DEBBO" else NERO; w = {"dearwave": 640, "Skunk": 450, "DEBBO": 470}[n]
    return f'''<svg class="a" style="left:{x}px;top:{y}px" width="1900" height="210"><path fill="{NERO}" d="M0 0L{w+30} 34L{w+760} 92L{w} 196L0 210Z"/><path fill="{c}" d="M0 18L{w+20} 50L{w+600} 93L{w-10} 176L0 190Z"/></svg>
    <div class="a u" style="left:{x+40}px;top:{y+56}px;font-size:100px;color:{tx}">{n}</div>'''
def b4():
    return b2(foto="ringhiera", sopra=nome_b("dearwave",0,40)+nome_b("Skunk",0,270)+nome_b("DEBBO",0,500))
def b5(righe, foto="vetro"):
    o = "".join(f'<div><span class="u" data-max="{96 if f else 76}" data-w="1180" style="display:inline-block;background:{ROSSO if f else NERO};padding:10px 26px 14px;font-size:{96 if f else 76}px;white-space:nowrap">{t}</span></div>' for t, f in righe)
    return b2(foto=foto, sopra=f'<div class="a" style="left:560px;bottom:150px">{o}</div>')
def b6(riga="e adesso", altro=("LA","PORCHETTA"), foto="tavola"):
    return f'''<div class="f" style="background:{ROSSO}"></div>{stella(470,-330,1900,NERO)}{GR}
    <div class="a" style="right:70px;top:150px;width:1000px;height:562px;border:8px solid {CREMA};overflow:hidden"><img src="{img(foto)}" style="width:1000px"></div>
    <div class="a u" style="left:66px;top:440px;font-size:64px;letter-spacing:-.03em">{riga}</div><div class="a u" style="left:56px;top:524px;font-size:250px">{altro[0]}</div>
    <div class="a u" data-w="1960" style="left:-18px;bottom:-14px;font-size:318px;white-space:nowrap">{altro[1]}</div>{logo("crema",230,x=70,y=70)}'''
def b7(foto="tiro_s"):
    ang = "".join(f'<path d="{d}"/>' for d in ("M60 190V60H190","M1730 60H1860V190","M60 890V1020H190","M1730 1020H1860V890"))
    return f'''<img class="live" src="{img(foto)}"><svg class="f" viewBox="0 0 1920 1080" fill="none" stroke="{CREMA}" stroke-width="12">{ang}</svg>
    <div class="a" style="left:110px;top:96px;font-size:54px;letter-spacing:-.03em"><span class="r">●</span> REC</div>
    <div class="a" style="right:110px;top:96px;font-size:54px;letter-spacing:-.03em">31.12.2026 20:38:34</div>
    <div class="a u" style="left:104px;bottom:96px;font-size:112px;line-height:.86">ZAZA<br>CAM</div>{logo("crema",180,dx=120,dy=120)}'''

FRASE = [("frase", 0), ("FORTE", 1)]
fr = f"{W}/frase.txt"      # una riga per pezzo, * davanti alla parola forte
if os.path.exists(fr): FRASE = [(r.lstrip("*"), r.startswith("*")) for r in open(fr).read().splitlines() if r]
PEZZI = {"A1_apertura": a1, "A2_cornice": a2, "A3_capitolo": a3, "A4_nomi": a4, "A5_sottotitolo": lambda: a5(FRASE), "A6_chiusura": a6, "A7_zazacam": a7,
         "B1_apertura": b1, "B2_cornice": b2, "B3_capitolo": b3, "B4_nomi": b4, "B5_sottotitolo": lambda: b5(FRASE), "B6_chiusura": b6, "B7_zazacam": b7,
         "A1b_apertura_porchetta": lambda: a1("LA PORCHETTA", "tavola_r", -20, 1320), "B1b_apertura_porchetta": lambda: b1(("LA","PORCHETTA"), "forno", -480, -170, 1.25)}
# adatta: data-w larghezza, data-h altezza (scala verticale da stampante termica), data-max corpo massimo
ADATTA = """async()=>{await document.fonts.ready;for(const e of document.querySelectorAll('[data-w]')){
 const d=e.dataset;let p=parseFloat(getComputedStyle(e).fontSize);p*=d.w/e.offsetWidth;if(d.max)p=Math.min(p,+d.max);e.style.fontSize=p+'px';
 if(d.h)e.style.transform=`scaleY(${d.h/e.offsetHeight})`;if(d.k)e.style.transform=`scaleY(${d.k})`}}"""
def main():
  OUT = os.path.abspath(sys.argv[2]); SOLO = sys.argv[3:]; os.makedirs(OUT, exist_ok=True)
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1920, "height": 1080})
    for n, fn in PEZZI.items():
        if SOLO and not any(n.startswith(s) for s in SOLO): continue
        h = f"{W}/{n}.html"; open(h, "w").write(f"<!doctype html><meta charset=utf-8><style>{CSS}</style><body>{fn()}</body>")
        pg.goto("file://" + h); pg.evaluate(ADATTA); pg.screenshot(path=f"{OUT}/{n}.png")
    b.close()

if __name__ == "__main__": main()
