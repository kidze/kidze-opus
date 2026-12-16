import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa
import numpy as np, pandas as pd
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import strategy_primary as sp
NAME="volcand"; DESCRIPTION="x"; REBALANCE=None
VOLWIN = int(sys.argv[2]) if len(sys.argv)>2 else 14
def make_weights(bars):
    h = bars.resample("1h")
    e = sp.signal(h)
    r = np.log(h.close).diff()
    bvol = r.mean(axis=1).rolling(24*VOLWIN, min_periods=24*3).std()*np.sqrt(24*365)
    d = bvol[bvol.index.hour == 23].reindex(bvol.index).ffill()   # set once a day at 23:00 bar close
    sc = (0.6 / d).clip(0.25, 2.0).round(1).fillna(1.0)
    w = pd.DataFrame({c: e*sc for c in bars.coins}, index=e.index) / len(bars.coins)
    w = w.where(h.close.notna(), 0.0)
    return h.to_5m(w).fillna(0.0)
