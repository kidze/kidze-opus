import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa
import numpy as np, pandas as pd
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import swing_premium as sp
NAME="own"; DESCRIPTION="x"; REBALANCE=None
def sig1(h, which):
    out=[]
    for win in sp.WINDOWS:
        z = sp._premium_z(h.ext["cb_"+which], h.close[which], win)
        for sm in sp.SMOOTH:
            zz = z.ewm(span=sm, min_periods=1).mean()
            for t in sp.THRESH:
                out.append(pd.Series(np.where(zz>t,1.0,np.where(zz<-t,-1.0,np.nan)),index=z.index).ffill().fillna(0))
    return sum(out)/len(out)
def make_weights(bars):
    h = bars.resample("1h"); vs = sp.vol_scale(h, bars.coins)
    eb, ee, e = sig1(h,"btc"), sig1(h,"eth"), sp.signal(h)
    w = pd.DataFrame({c: e for c in bars.coins}, index=e.index)
    if sys.argv[2] == "own":
        w["btc"] = eb; w["eth"] = ee
    elif sys.argv[2] == "avg":
        w = pd.DataFrame({c: (eb+ee)/2 for c in bars.coins}, index=e.index)
    w = w.mul(vs, axis=0) / len(bars.coins)
    return h.to_5m(w.where(h.close.notna(), 0.0)).fillna(0.0)
