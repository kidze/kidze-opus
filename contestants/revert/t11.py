from lib import *
bars=load_dev()
Ls=(3,6,12,24,48,72)
Zc = zscores2(bars,Ls)
for L,thr,D,T in [(24,4,0.08,36),(48,4,0.09,36)]:
    w=port2(bars,Zc,Ls,L,thr=thr,D=D,T=T)
    scored(w,bars,tag=f"all    L{L}")
    for excl in [["btc"],["btc","eth"]]:
        w2=w.copy(); w2[excl]=0.0
        scored(w2,bars,tag=f"no {excl} L{L}")
    for keep in ["sol","xrp","ada","doge","eth","btc"]:
        w2=w.copy(); 
        for c in w2.columns:
            if c!=keep: w2[c]=0.0
        scored(w2,bars,tag=f"only {keep} L{L}")
