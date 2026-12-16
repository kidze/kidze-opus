import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *
import trend_core as tc
b = bars()
for fd, fmin, sm in [(3, 0.000025, 0.5), (3, 0.0001, 0.5), (7, 0.00005, 0.5), (1.5, 0.00005, 0.5), (3, 0.00005, 0.75), (3, 0.00005, 1.0)]:
    tc.FUND_DAYS = fd
    w = tc.trend_weights(b, sm, fmin)
    print("fd", fd, "fmin", fmin, "short", sm, fmt(ev(w, reb="1D", full=True)), flush=True)
