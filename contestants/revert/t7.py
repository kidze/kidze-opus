from lib import *
bars=load_dev()
Ls=(12,24,48,72,144)
Zc = zscores2(bars,Ls)
for L,thr,D,T in [(24,4,0.07,36),(48,4,0.09,36),(72,3.5,0.09,36),(48,4,0.07,24)]:
    w=port2(bars,Zc,Ls,L,thr=thr,D=D,T=T)
    s,res,m=scored(w,bars,tag=f"L{L} thr{thr} D{D} T{T}")
    for nm,ww in [("late5",w.shift(1)),("late10",w.shift(2)),("late15",w.shift(3)),("early(cheat)",w.shift(-1))]:
        evalw(ww*s,bars,tag="   "+nm)
    evalw(w*s,bars,fee=0.002,tag="   2xcost")
    evalw(w*s,bars,fee=0.003,tag="   3xcost")
