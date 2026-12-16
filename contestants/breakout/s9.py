import warnings; warnings.filterwarnings("ignore")
from s8 import *
import s8
d,f0 = feats("4h")
P = [(40,20,0),(80,40,0),(160,80,0)]
def mkexp(a,b,thr):
    def fn(d,f,c):
        A = atr_df(d,a); B = atr_df(d,b)
        e = (A[c]/B[c])>thr
        return e,e
    return fn
for a,b in [(5,30),(10,60),(20,100),(10,120),(20,180)]:
    for thr in [0.9,1.0,1.1,1.25]:
        w = d.to_5m(ens3("4h",P,mkexp(a,b,thr)))
        o,_ = ev(w, rebalance="1D"); show(f"exp {a}/{b}>{thr}", o)
