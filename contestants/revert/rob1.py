from lib import *
import strategy_primary as sp
import itertools
bars=load_dev()
w=sp.make_weights(bars); S=0.359
A=dict(start="2020-01-01",end="2024-01-01")
print("== per coin (same scale 0.359 for comparability, standalone)")
for c in sp.COINS:
    w2=w.copy()
    for k in w2.columns:
        if k!=c: w2[k]=0.0
    evalw(w2*S,bars,tag=f"  {c}",**A)
print("== placebo: shift signals by N days (should destroy edge)")
for nd in [1,3,7,14,30,90]:
    evalw(w.shift(nd*288)*S,bars,tag=f"  shift {nd}d",**A)
print("== placebo: reverse sign (short the flush)")
evalw(-w*S,bars,tag="  short instead",**A)
