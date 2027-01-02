"""Tavola identity + zip per le grafiche Kick. Uso: python3 kit.py"""
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Q=Path(__file__).resolve().parent; B=Q.parents[1]/"brand"
N,C,R="#0E0E0E","#F3EFE6","#D02F36"
def f(n,s,w=None):
    t=ImageFont.truetype(str(B/"font"/n),s)
    if w: t.set_variation_by_axes([w])
    return t
U="Unbounded-VF.ttf"; M="SpaceMono-Regular.ttf"; MB="SpaceMono-Bold.ttf"
im=Image.new("RGB",(1920,1440),N); d=ImageDraw.Draw(im)
d.text((80,60),"broke kiddz",font=f(U,76,700),fill=C)
d.text((80,165),"bigg dreamz · Aprilia 41°35'N 12°39'E · sogna oggi, paga domani",font=f(M,28),fill=C)
for i,(bg,l) in enumerate([(N,"crema"),(C,"nero"),(R,"crema"),(C,"rosso")]):
    x=80+i*446; d.rectangle((x,250,x+422,550),fill=bg,outline=C,width=2)
    g=Image.open(B/f"loghi/BK_B-stella_{l}.png").convert("RGBA"); g=g.crop(g.getchannel("A").getbbox())
    g.thumbnail((250,150)); im.paste(g,(x+211-g.width//2,400-g.height//2),g)
def riga(y,t,cs):
    d.text((80,y),t,font=f(MB,26),fill=C); w=1760//len(cs)
    for i,(n,h) in enumerate(cs):
        x=80+i*w; d.rectangle((x,y+46,x+w-20,y+166),fill=h,outline=C if h==N else None,width=2)
        d.text((x,y+176),n,font=f(MB,24),fill=C); d.text((x,y+206),h,font=f(M,24),fill=C)
riga(600,"base e accenti",[("nero",N),("crema",C),("rosso",R),("cromo","#B8B8B2")])
riga(880,"colori voce: uno solo per grafica, su nero",[("verde","#49C33C"),("viola","#C96CE8"),("teal","#24A0B9"),("blu","#5859DC"),("giallo","#E9F51B"),("arancio","#F17522")])
for i,(n,u,t) in enumerate([("Unbounded","titoli",f(U,42,700)),("Space Mono","testi e info",f(MB,46)),("Anton","elenchi di nomi",f("Anton-Regular.ttf",56)),("Permanent Marker","scritte a mano",f("PermanentMarker-Regular.ttf",42))]):
    x=80+i*446; d.text((x,1250),n,font=t,fill=C,anchor="ls"); d.text((x,1275),u,font=f(M,24),fill=C)
d.text((80,1360),"il logo non si ridisegna: usa i file PNG della cartella loghi",font=f(MB,28),fill=C)
im.save(Q/"2_TAVOLA_IDENTITY.png")
with zipfile.ZipFile(Q/"broke_kiddz_kit_kick.zip","w",zipfile.ZIP_DEFLATED) as z:
    for p in ("1_LEGGIMI_E_PROMPT.txt","2_TAVOLA_IDENTITY.png"): z.write(Q/p,p)
    z.write(B/"BRAND_BIBLE_v1.1.pdf","BRAND_BIBLE_v1.1.pdf")
    for s in ("loghi","font"):
        for p in sorted((B/s).iterdir()): z.write(p,f"{s}/{p.name}")
