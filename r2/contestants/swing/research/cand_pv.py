import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa
import numpy as np, pandas as pd
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import strategy_primary as sp
NAME="pv"; DESCRIPTION="x"; REBALANCE=None
MODE = sys.argv[2]
def make_weights(bars):
    h = bars.resample("1h")
    e = sp.signal(h)
    r = np.log(h.close).diff()
    if MODE == "coin":
        v = r.rolling(24*14, min_periods=24*3).std()*np.sqrt(24*365)
        v = v[v.index.hour == 23].reindex(v.index).ffill()
        sc = (0.8 / v).clip(0.2, 2.0).round(1).fillna(0.0)
        w = sc.mul(e, axis=0) / len(bars.coins)
    elif MODE == "btceth":
        bv = r[["btc","eth"]].mean(axis=1).rolling(24*14, min_periods=24*3).std()*np.sqrt(24*365)
        d = bv[bv.index.hour == 23].reindex(bv.index).ffill()
        sc = (0.5 / d).clip(0.25, 2.0).round(1).fillna(1.0)
        w = pd.DataFrame(0.0, index=e.index, columns=bars.coins); w["btc"]=e*sc/2; w["eth"]=e*sc/2
    return h.to_5m(w.where(h.close.notna(), 0.0)).fillna(0.0)
