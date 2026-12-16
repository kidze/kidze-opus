import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat3 import ens
b = bars()
for kw in [dict(gate_short=0.0), dict(gate_short=0.0, short=1.0), dict(gate_short=1.0, short=1.0), dict(gate_short=0.0, short=0.75), dict(gate_short=0.5, short=0.75)]:
    w = ens(b, **kw)
    print(kw, fmt(ev(w, reb="1D", full=True)), flush=True)
