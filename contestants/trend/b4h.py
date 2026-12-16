import numpy as np, pandas as pd
import trendlib

def chan4(bars, Ns=(10,20,40,80,160), ks=(2.0,3.0), htf="4h", atrn=20, vspan=60, tv=0.6, sscale=0.5, offs_h=(0,)):
    """channel breakout evaluated every `htf`; N in days; ATR from daily bars (completed days only)."""
    D = bars.resample("24h")
    hb = pd.Timedelta(htf)
    per = int(pd.Timedelta("24h")/hb)
    outs = []
    for oh in offs_h:
        origin = pd.Timestamp("1970-01-01", tz="UTC") + pd.Timedelta(hours=oh)
        H = bars.resample(htf, origin=origin)
        C, HI, LO = H.close, H.high, H.low
        atrs = {}
        pc = D.close.shift(1)
        tr = np.maximum(D.high - D.low, np.maximum((D.high - pc).abs(), (D.low - pc).abs()))
        atr_d = tr.rolling(atrn).mean()
        s = atr_d.copy(); s.index = s.index + pd.Timedelta("24h")
        atr_h = s.reindex(C.index + hb, method="ffill"); atr_h.index = C.index
        parts = []
        for N in Ns:
            for k in ks:
                out = pd.DataFrame(0.0, index=C.index, columns=C.columns)
                for c in C.columns:
                    out[c] = trendlib._chan(C[c].to_numpy(float), HI[c].to_numpy(float), LO[c].to_numpy(float),
                                            atr_h[c].to_numpy(float), int(N*per), float(k), True)
                parts.append(out)
        S = trendlib.blend(parts)
        listed = C.notna()
        # vol from daily closes, mapped
        v = trendlib.vol_ann(D.close, vspan); vs = v.copy(); vs.index = vs.index + pd.Timedelta("24h")
        vh = vs.reindex(C.index + hb, method="ffill"); vh.index = C.index
        S = S.where(listed); S = S.where(S >= 0, S * sscale)
        n = listed.sum(axis=1).clip(lower=1)
        w = (S * (tv / vh).clip(upper=3.0)).div(n, axis=0).where(listed)
        outs.append(H.to_5m(w.fillna(0.0)).fillna(0.0))
    w = outs[0]
    for o in outs[1:]: w = w + o
    return w / len(outs)
