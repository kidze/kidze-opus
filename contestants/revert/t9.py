from lib import *
bars=load_dev()
Ls=(3,6,12,24,48,72)
Zc = zscores2(bars,Ls)
def sleeves(specs, w0=0.5, gmax=1.5):
    W=None
    for (L,thr,D,T) in specs:
        w=port2(bars,Zc,Ls,L,thr=thr,D=D,T=T,w0=w0,gmax=gmax)
        W = w if W is None else W+w
    return W
sets = {
 "A5": [(6,4.5,0.06,12),(12,4,0.06,24),(24,4,0.08,36),(48,4,0.09,36),(72,3.5,0.10,36)],
 "A3": [(12,4,0.06,24),(24,4,0.08,36),(72,3.5,0.10,36)],
 "A2": [(12,4,0.06,24),(48,4,0.09,36)],
 "B5": [(6,4.5,0.05,12),(12,4,0.05,24),(24,4,0.07,36),(48,4,0.08,36),(72,3.5,0.09,36)],
 "C5": [(6,4.5,0.07,18),(12,4,0.07,36),(24,4,0.09,48),(48,4,0.10,48),(72,3.5,0.12,48)],
}
for k,v in sets.items():
    w=sleeves(v, w0=0.5/len(v)*2)
    s,res,m=scored(w,bars,tag=k)
    evalw(w.shift(1)*s,bars,tag="   late5")
    evalw(w*s,bars,fee=0.002,tag="   2x")
