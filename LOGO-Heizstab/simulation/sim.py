import struct
from netz import N
hw=lambda f: struct.unpack('>f',struct.pack('>f',f)[:2]+b'\0\0')[0]   # nur High-Word (Länge 1)
class L:
    def __init__(s): s.v={k:0 for k in "NI1 NI2 NI3 NI4 NI5 M1 M2 M3 M4 AM1 AM2 AM3 AM4 Q1 Q2 Q3 NAI1".split()}; s.v["hi"]=1; s.t={}; s.vm={}
    def g(s,e): return (not s.v[e[1:]]) if e[0]=="!" else s.v[e]
    def zyk(s,dt,h):
        v=s.v
        neu={}
        for nr,ty,_,e,p,o in N:
            x=[s.g(i) for i in e]
            if ty=="FI": r=int(s.vm.get(p["vm"],0))
            elif ty=="ARI": a=[0 if q=="0" else v[q] for q in p["v"]]; r=a[0]-a[1]-a[2]-a[3]
            elif ty=="AMP": r=x[0]
            elif ty in("DIF","THR"):
                on=p["on"]; off=p.get("off",on+p.get("delta",0)); q=v.get(nr,0)
                r=1 if x[0]>on else 0 if x[0]<=off else q
            elif ty=="AND": r=int(all(x))
            elif ty=="OR": r=int(any(x))
            elif ty=="UHR": r=int(p["von"]<=h<p["bis"])
            elif ty=="TON": s.t[nr]=s.t.get(nr,0)+dt if x[0] else 0; r=int(bool(x[0]) and s.t[nr]>=p["t"])
            elif ty=="WISCH": s.t[nr]=s.t.get(nr,0)+dt if x[0] else 0; r=int(bool(x[0]) and s.t[nr]<=p["t"])
            elif ty=="RS": r=0 if x[1] else 1 if x[0] else v.get(nr,0)
            v[nr]=r
            if o: 
                if o[0]=="M": neu[o]=r       # Merker: im naechsten Zyklus gueltig
                else: v[o]=r
        v.update(neu)
def lauf(pvf,hausf,soc=100,dauer=3600,start=12.,cmd=None,stale=None,pmax=5000,cap=10000):
    l=L(); hist=[]; dt=.5; imp=0; heiz=0; n=0; last=0; akkuheiz=0;t=0
    while t<dauer:
        if cmd: cmd(l,t)
        k=sum(l.v[q] for q in("Q1","Q2","Q3"))*1000
        pv=pvf(t); bil=pv*.96-hausf(t)-k
        if bil>0: b=-min(bil,pmax) if soc<100 else 0
        else: b=min(-bil,pmax) if soc>5 else 0
        soc=min(100,max(0,soc-b*dt/3600/cap*100))
        netz=-(bil+b)
        if t%4<dt and not(stale and t>=stale):
            for vm,x in((2,pv),(8,soc),(16,netz/3+40),(20,netz/3-90),(24,netz/3+50)): l.vm[vm]=hw(x)
            l.v["NAI1"]=int(b)
        l.zyk(dt,start+t/3600); 
        if k!=last: n+=1; hist.append((int(t),k//1000)); last=k
        imp+=max(0,netz)*dt/3600; heiz+=k*dt/3600; akkuheiz+=max(0,b)*dt/3600 if k else 0
        t+=dt
    return dict(schalt=n,verlauf=hist[:12],ende=l.v,bezug=round(imp),heiz=round(heiz),akku_beim_heizen=round(akkuheiz),soc=round(soc,1))
if __name__=="__main__":
    c=lambda x:lambda t:x
    def z(n,r): print(f"{n}\n   Verlauf(s,Stufen)={r['verlauf']} Wechsel={r['schalt']} Heiz={r['heiz']}Wh Bezug={r['bezug']}Wh Akku={r['akku_beim_heizen']}Wh SOC={r['soc']}")
    for p in(1000,1800,2900,3900,5000,8000): z(f"Akku voll, PV {p}, Haus 500",lauf(c(p),c(500)))
    z("Akku 50%, PV 5000",lauf(c(5000),c(500),soc=50)); z("Akku 50%, PV 8000",lauf(c(8000),c(500),soc=50))
    z("Wolke bei 1000-1600s, Akku voll",lauf(lambda t:800 if 1000<t<1600 else 6000,c(500)))
    z("Wolke ohne Akku (soc 5)",lauf(lambda t:800 if 1000<t<1600 else 6000,c(500),soc=5,pmax=0))
    import math; z("Wechselhaft",lauf(lambda t:3500+2500*math.sin(t/90),c(500),dauer=7200))
    z("Kochen 3kW ab 1000s bis 1500",lauf(c(5000),lambda t:3500 if 1000<t<1500 else 500))
    def hand(l,t): l.v["NI2"]=l.v["NI3"]=l.v["NI5"]=int(t>10)
    z("Hand vergessen, Nacht 21h",lauf(c(0),c(500),soc=5,start=16,dauer=9000,cmd=hand))
    def sperr(l,t): hand(l,t); l.v["NI1"]=int(t>100)
    z("Sperre schlaegt Hand",lauf(c(6000),c(500),cmd=sperr))
    z("Sperre in Automatik ab 600s",lauf(c(6000),c(500),cmd=lambda l,t:l.v.__setitem__("NI1",int(t>600))))
    z("Modbus-Ausfall 600s, Uhr stoppt 20:00",lauf(lambda t:6000 if t<700 else 0,c(500),stale=600,start=19,dauer=5400))
    # Altes Programm: Signal = PV(DC) - WR-Abgabe(AC)
    print("ALT, Akku voll, PV5000: Signal =",5000-5000*.96,"W (Schwelle 500)")
