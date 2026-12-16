import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat2 import ens
b = bars()
for kw in [dict(), dict(btc_gate=0.5), dict(btc_gate=0.0), dict(er_days=10, er_floor=0.2), dict(er_days=20, er_floor=0.2), dict(er_days=20, er_floor=0.35), dict(vol_days=20, btc_gate=0.5)]:
    w = ens(b, **kw)
    print(kw, fmt(ev(w, reb="1D", full=True)), flush=True)
