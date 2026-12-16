import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat import trend_weights
b = bars()
bpd = {"1h":24,"2h":12,"4h":6}
for tf in ["1h","4h","2h"]:
  m = bpd[tf]
  for looks in [(5,10,20),(3,6,12,24),(7,14,28),(10,20,40),(5,10,20,40)]:
    for short in [1.0,0.5]:
        w = trend_weights(b, tf=tf, looks=tuple(L*m for L in looks), kind="sma", short=short, vol_n=30*m)
        o = ev(w, reb="1D", full=False)
        print(tf, looks, short, fmt(o), flush=True)
