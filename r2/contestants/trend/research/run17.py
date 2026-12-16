import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *
import numpy as np, pandas as pd
import trend_core as tc
b = bars()
orig = tc._one
def make_one(fund_days):
    def _one(bars, tf, m, short_mult, fund_short_min):
        d = bars.resample(tf); c = d.close
        sig = 0.0
        for L in tc.LOOKS_DAYS:
            n = L*m; sig = sig + np.sign(c / c.rolling(n, min_periods=n).mean() - 1.0).fillna(0.0)
        sig = sig/3
        up = (sig["btc"] > 0).astype(float); alts = [x for x in sig.columns if x != "btc"]
        a = sig[alts]; sig[alts] = a.where(a <= 0, a.mul(up, axis=0))
        sig = sig.where(sig > 0, sig*short_mult)
        f = d.funding_rate.rolling(max(1, int(fund_days*m)), min_periods=1).mean()
        sig = sig.where(~((sig < 0) & (f < fund_short_min)), 0.0)
        n = tc.VOL_DAYS*m; vol = np.log(c).diff().rolling(n, min_periods=n).std()*np.sqrt(m)
        return d.to_5m((sig*0.02/vol).replace([np.inf,-np.inf],np.nan).fillna(0.0)/6)
    return _one
for fd in [1, 3]:
    tc._one = make_one(fd)
    for fmin in [0.00005, 0.0]:
        print("fund_mean_days", fd, fmin, fmt(ev(tc.trend_weights(b, 0.5, fmin), reb="1D", full=True)), flush=True)
