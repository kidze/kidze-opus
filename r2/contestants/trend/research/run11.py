import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat3 import ens
b = bars()
# plateau around the gated design
for kw in [dict(looks_days=(8,16,32)), dict(looks_days=(12,24,48)), dict(looks_days=(15,30,60)), dict(looks_days=(5,10,20,40)), dict(tfs=("2h","4h","6h","8h","12h")), dict(vol_days=20), dict(vol_days=45)]:
    w = ens(b, **kw)
    print(kw, fmt(ev(w, reb="1D", full=False)), flush=True)
