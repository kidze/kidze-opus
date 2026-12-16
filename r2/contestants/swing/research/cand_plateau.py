import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa
import numpy as np, pandas as pd
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import swing_premium as sp
NAME="pl"; DESCRIPTION="x"; REBALANCE=None
V = {"w_short": dict(windows=(24,48,96)), "w_long": dict(windows=(168,336,720)),
     "t_low": dict(thresh=(0.25,0.5)), "t_high": dict(thresh=(1.0,1.5)), "s_fast": dict(smooth=(1,2)),
     "s_slow": dict(smooth=(6,12)), "single": dict(windows=(168,), smooth=(3,), thresh=(1.0,))}[sys.argv[2]]
def make_weights(bars):
    h = bars.resample("1h")
    e = sp.signal(h, **V) * sp.vol_scale(h, bars.coins)
    w = pd.DataFrame({c: e for c in bars.coins}, index=e.index) / len(bars.coins)
    return h.to_5m(w.where(h.close.notna(), 0.0)).fillna(0.0)
