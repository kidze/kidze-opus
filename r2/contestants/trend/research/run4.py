import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat import trend_weights
b = bars()
bpd = {"4h":6,"6h":4,"8h":3,"12h":2}
cfgs = []
for looks in [(8,16,32),(12,24,48),(15,30,60),(10,20,40,80),(6,12,24,48)]:
    cfgs.append(("4h", looks, 30))
for tf in ["6h","8h","12h"]:
    cfgs.append((tf,(10,20,40),30))
cfgs.append(("4h",(10,20,40),20))
cfgs.append(("4h",(10,20,40),45))
for tf, looks, vn in cfgs:
  m = bpd[tf]
  for short in [0.5, 1.0]:
    w = trend_weights(b, tf=tf, looks=tuple(L*m for L in looks), kind="sma", short=short, vol_n=vn*m)
    o = ev(w, reb="1D", full=False)
    print(tf, looks, vn, short, fmt(o), flush=True)
