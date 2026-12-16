import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat import trend_weights
b = bars()
base = dict(tf="4h", looks=(60,120,240), kind="sma")
for short in [1.0, 0.5]:
  for fc in [None, 0.0003, 0.0005]:
    for vt in [True, False]:
      for vn in ([30*6, 10*6] if vt else [0]):
        w = trend_weights(b, short=short, fund_cut=fc, voltgt=vt, vol_n=vn or 180, **base)
        o = ev(w, reb="1D", full=False)
        print(short, fc, vt, vn, fmt(o), flush=True)
