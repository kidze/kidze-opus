import warnings; warnings.filterwarnings("ignore")
from s4 import *
d,_ = feats("4h")
exp1 = lambda f,c: f['expand'][c]>1.0
P = [(40,20,0),(80,40,0),(160,80,0)]
for tag,kw in [("both",{}),("long-only",dict(shorts=False))]:
    w = d.to_5m(ens("4h",P,exp1,**kw))
    o,_ = ev(w, rebalance="1D"); show(tag, o); sc=o['scale']
    if tag=="both":
        for c in COINS:
            wc = w.copy()
            for x in COINS:
                if x!=c: wc[x]=0.0
            o2,_ = ev(wc, scale=sc, rebalance="1D"); show("  only "+c, o2)
        # shorts only
        ws = d.to_5m(ens("4h",P,exp1)); 
        wl = ws.clip(lower=0); wsh = ws.clip(upper=0)
        o2,_ = ev(wl, scale=sc, rebalance="1D"); show("  long leg", o2)
        o2,_ = ev(wsh, scale=sc, rebalance="1D"); show("  short leg", o2)
