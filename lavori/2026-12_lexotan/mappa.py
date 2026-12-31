"""Genera cues3d_dietro.json, cues3d_davanti.json e testo_2d.json (tempi in secondi, pixel 1920x1080)."""
import json
D=[];F=[]
def c(w,t,end,cap,x,y,o,L=D,out=99,wave=0,**k):
    d=dict(w=w,t=t,out=out,end=end,cap=cap,x=x,y=y,o=o,**k)
    if wave:d['wave']=1
    L.append(d)
# E anche se mi crolla il mondo addosso / mi comporterò da uomo
c("E ANCHE SE MI CROLLA IL",16.14,17.72,60,"c",120,[950,520])
c("MONDO",16.92,17.72,145,960,320,[900,560],wave=1); c("ADDOSSO",17.08,17.72,80,1260,440,[950,600])
c("MI COMPORTERÒ",17.72,19.08,66,106,800,[1150,760],F); c("DA UOMO",18.36,19.08,150,100,980,[1150,860],F)
# Fanculo a sta vita / che continua a dacce contro
c("FANCULO",24.62,25.72,165,600,245,[1100,560],out=25.46,oo=[900,600],wave=1); c("A STA VITA",24.9,25.72,72,1130,365,[950,560],out=25.46,oo=[900,600])
c("CHE CONTINUA A DACCE",25.62,27.0,62,"c",125,[1000,600]); c("CONTRO",26.3,27.0,180,"c",340,[1000,680],wave=1)
# Da qua voglio andà via / però è casa mia
c("DA QUA VOGLIO",31.86,33.36,66,106,820,[1100,800],F,out=33.1,oo=[1100,800]); c("ANDÀ VIA",32.46,33.36,140,100,990,[1100,900],F,out=33.1,oo=[1100,900])
c("PERÒ È",33.06,34.2,62,"c",110,[1000,520],out=33.94,oo=[1050,600]); c("CASA MIA",33.38,34.2,165,"c",310,[1000,560],out=33.94,oo=[1050,650],wave=1)
# Io non spero che sta vita / faccia al caso tuo
c("IO NON SPERO",34.3,35.76,130,"c",270,[1150,760],out=35.5,oo=[1150,760],wave=1); c("CHE STA VITA",34.94,35.76,84,"c",400,[1150,760],out=35.5,oo=[1150,760])
c("FACCIA AL",35.66,36.48,80,"c",190,[1150,800]); c("CASO TUO",35.96,36.48,180,"c",410,[1150,800],wave=1)
# Ora che queste canzoni / suonano come addio
c("ORA CHE QUESTE",49.44,51.0,70,"c",115,[1100,620],out=50.76,oo=[1100,700]); c("CANZONI",50.06,51.0,160,"c",310,[1100,650],out=50.76,oo=[1100,700],wave=1)
c("SUONANO COME",50.86,51.60,70,"c",115,[1150,650]); c("ADDIO",50.98,51.60,190,"c",340,[1150,700],wave=1)
# Lacrime sul lungotevere ... e scappo (prova approvata)
P=json.load(open('cues3d.json'));fine={"LACRIME":52.9,"SUL":53.8,"LUNGO":53.8,"TEVERE":53.8,"DA ULTIMO":54.32,"BACIO":54.32,"UN’ULTIMA":55.64,"IMMAGINE":55.64,"ME GUARDO":57,"ROMA":57,"E SCAPPO":57}
for q in P: q['end']=fine[q['w']]; D.append(q)
# Un treno in ritardo / un diavolo vestito d'angelo
c("UN TRENO",64.72,65.6,72,70,215,[900,560],wave=1); c("IN RITARDO",65.04,65.6,64,70,325,[900,600])
c("UN DIAVOLO",65.7,67.04,92,100,830,[1200,800],F); c("VESTITO D’ANGELO",66.06,67.04,72,100,950,[1200,900],F)
# Non è una canzone d'amore / perché t'ho amato e t'ho odiato
c("NON È UNA",69.6,71.0,66,74,300,[1250,560],out=70.66,oo=[1250,620]); c("CANZONE",69.76,71.0,118,70,460,[1250,600],out=70.66,oo=[1250,620],wave=1); c("D’AMORE",70.26,71.0,118,70,620,[1250,650],out=70.66,oo=[1250,650],wave=1)
c("PERCHÉ",70.8,73,62,74,170,[1150,620]); c("T’HO AMATO",71.02,73,122,70,330,[1150,650],wave=1); c("E T’HO",71.44,73,76,74,470,[1400,700]); c("ODIATO",71.6,73,165,68,690,[1400,720],wave=1)
SPOSTA=-.04  # la versione finale su Drive e' un fotogramma piu' avanti della prima
for q in D+F:
    for k in('t','out','end'):
        if q[k]<72.9:q[k]=round(q[k]+SPOSTA,2)
json.dump(D,open('cues3d_dietro.json','w'),ensure_ascii=False,indent=0);json.dump(F,open('cues3d_davanti.json','w'),ensure_ascii=False,indent=0)
T=[b for b in json.load(open('testo_prova.json')) if not 16.05<b['da']<19.05]
def b(da,a,pos,*righe):
    R=[]
    for r in righe:
        o=[]
        for q in r.split():
            w,t=q.rsplit('@',1);o.append([w.strip('*'),float(t)]+([1] if w[0]=='*' else []))
        R.append(o)
    T.append(dict(da=da,a=a,pos=pos,righe=R))
b(27.2,27.86,'sx','Fratè@27.2 vattene,@27.36')
b(27.88,29.08,'sx','scappa@27.88 via@28.14 da@28.32 sta@28.46','*merda@28.6')
b(29.14,30.1,'sx','Perché@29.14 qua@29.54','non@29.74 c’è@29.88 mai@30.0')
b(30.12,31.6,'sx','*posto@30.18','e@30.58 non@30.62 puoi@30.7 alzà@30.86 la@31.08 cresta@31.24')
b(36.8,38.06,'sx','Ti@36.8 voglio@37.08 sì@37.48','*lontana@37.62')
b(38.08,38.96,'sx','sì@38.08 da@38.26 casa@38.42 mia@38.58')
b(39.16,40.6,'dx','Fuori@39.16 dalla@39.74 mia@39.98','*testa@40.26')
b(40.64,41.86,'sx','come@40.64 un@40.8 cenno@40.94','*d’addio@41.36')
b(42.0,43.06,'sx','Ho@42.0 visto@42.04 la@42.24','*morte@42.46','in@42.8 faccia@42.9')
b(43.1,44.16,'sx','e@43.1 gli@43.14 ho@43.22 fatto@43.32 un@43.46','*inchino@43.56')
b(44.4,45.62,'sx','Non@44.4 provare@44.58','a@45.02 rimediare@45.12')
b(45.66,46.78,'sx','se@45.66 ora@45.84 mi@46.02 fai@46.14','*schifo@46.24')
b(46.84,48.14,'sx','Non@46.84 siamo@47.1 mai@47.34 stati@47.46','*insieme@47.76')
b(48.2,49.3,'sx','Non@48.2 sei@48.34 mai@48.48 stata@48.6','*mia@48.92')
b(57.0,58.16,'sx','Amore@57.0','*fuggi@57.36','via@57.72 con@57.84 me@58.0')
b(58.38,59.26,'sx','faccio@58.38 du’@58.52','*soldi@58.64','e@58.94 ’nnamo@59.0')
b(59.5,60.82,'sx','Però@59.5 io@59.82 ’ndo@60.02 posso@60.16','*annà@60.42')
b(60.84,62.06,'sx','se@60.84 da@60.9 un@61.0','*palazzo@61.12','passo@61.46 a@61.64 un@61.72 altro@61.8')
b(62.1,63.4,'sx','Pe’@62.1 salvamme@62.36 da@62.66','*st’inferno@62.76')
b(63.44,64.56,'sx','me@63.44 serve@63.54 un@63.72','*miracolo@63.88')
b(67.2,69.4,'sx','Ancora@67.2 te@67.38 sogno@67.5','ad@67.84 occhi@67.9 aperti@68.08','*innamorato@68.64')
json.dump(sorted(T,key=lambda q:q['da']),open('testo_2d.json','w'),ensure_ascii=False,indent=0)
print(len(D),len(F),len(T))
