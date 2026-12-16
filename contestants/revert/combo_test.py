from lib import *
import itertools
import strategy_primary as sp
bars=load_dev(); A=dict(start="2020-01-01",end="2024-01-01")
P=((12,.06,36),(24,.08,48),(48,.09,48),(72,.10,48)); D2=((24,.09,48),(48,.11,60),(72,.12,72),(144,.14,72))
def build(sl_p, sl_d, thrp=4.0, thrd=5.0):
    sp.THR=thrp; sp.SLEEVES=sl_p; w1=sp.make_weights(bars)
    sp.THR=thrd; sp.SLEEVES=sl_d; w2=sp.make_weights(bars)
    return w1,w2
w1,w2=build(P,D2)
for nm,w in [("primary",w1),("alt2",w2),("sum",w1+w2),("sum (0.5/0.5)",0.5*w1+0.5*w2)]:
    s,r,m=scored(w,bars,tag=nm,**A)
    evalw(w.shift(1)*s,bars,tag="    late5",**A)
    evalw(w*s,bars,fee=0.002,tag="    2x",**A)
    print("    max gross at scale",round(w.abs().sum(axis=1).max()*s,2))
