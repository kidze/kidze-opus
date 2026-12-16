import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
kw = dict(filters=F4, mratio=(0.5,0.75,1.0))
w = core.make(b, **kw)
o,r = ev(w, rebalance="1D"); show("base", o); sc=o['scale']
# half-year returns
nav = r.nav; h = nav.resample("QS").last(); q = (h/h.shift(1)-1).dropna()
print("quarterly:", " ".join(f"{x:+.2f}" for x in q.values))
print("positive quarters", (q>0).sum(), "of", len(q))
print("--- leave-one-out (rescaled to 20%dd)")
for c in COINS:
    wc = w.copy(); wc[c]=0.0
    o2,_ = ev(wc, rebalance="1D"); show(f"  without {c}", o2)
print("--- single coin (scaled to 20% dd each)")
for c in COINS:
    wc = w.copy()
    for x in COINS:
        if x!=c: wc[x]=0.0
    o2,_ = ev(wc, rebalance="1D"); show(f"  only {c}", o2)
print("--- long only / short only (own scale)")
o2,_=ev(w.clip(lower=0), rebalance="1D"); show("  long leg own scale", o2)
o2,_=ev(w.clip(upper=0), rebalance="1D"); show("  short leg own scale", o2)
o2,_=ev(w.clip(lower=0), rebalance="1D", scale=sc); show("  long leg @ base scale", o2)
o2,_=ev(w.clip(upper=0), rebalance="1D", scale=sc); show("  short leg @ base scale", o2)
print("max gross scaled", (w.abs().sum(axis=1)*sc).max(), " mean gross", (w.abs().sum(axis=1)*sc).mean())
