import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat import trend_weights
b = bars()
grid = []
for tf in ["1D","4h"]:
  mult = 1 if tf=="1D" else 6
  for kind in ["sma","dc","mom","ema"]:
    for looks in [(10,20,40),(20,40,80,160),(40,80,160)]:
      for short in [1.0,0.5,0.0]:
        lk = tuple(int(L*mult) if kind!="ema" else int(L*mult/2) for L in looks)
        w = trend_weights(b, tf=tf, looks=lk, kind=kind, short=short, vol_n=30*mult)
        o = ev(w, reb="1D", full=False)
        print(tf, kind, looks, short, fmt(o), flush=True)
