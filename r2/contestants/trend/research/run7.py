import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat import trend_weights
import numpy as np, pandas as pd
b = bars()
d = b.resample("4h")
w0 = trend_weights(b, tf="4h", looks=(60,120,240), kind="sma", short=0.5, vol_n=180)
print("base", fmt(ev(w0, reb="1D", full=False)), flush=True)
cb = d.ext["cb_btc"]; prem = cb / d.close["btc"] - 1
print(prem.describe())
for n in [6, 42]:
    p = prem.rolling(n, min_periods=1).mean()
    for mult in [0.5, 0.0]:
        g = pd.Series(np.where(p < 0, mult, 1.0), index=p.index).where(p.notna(), 1.0)
        g5 = d.to_5m(g).fillna(1.0)
        w = w0.where(w0 <= 0, w0.mul(g5, axis=0))
        print("cbprem", n, mult, fmt(ev(w, reb="1D", full=False)), flush=True)
# BTC gate on alt longs
c = d.close["btc"]
bt = sum(np.sign(c / c.rolling(L).mean() - 1).fillna(0) for L in (60,120,240))/3
g5 = d.to_5m((bt > 0).astype(float)).fillna(0)
w = w0.copy()
alts = [x for x in w.columns if x != "btc"]
w[alts] = w[alts].where(w[alts] <= 0, w[alts].mul(0.5 + 0.5 * g5, axis=0))
print("btcgate half", fmt(ev(w, reb="1D", full=False)), flush=True)
# stablecoin supply growth tilt
st = d.ext["stable_usd"]; gr = st / st.shift(6*30) - 1
g = pd.Series(np.where(gr < 0, 0.5, 1.0), index=gr.index).where(gr.notna(), 1.0)
g5 = d.to_5m(g).fillna(1.0)
w = w0.where(w0 <= 0, w0.mul(g5, axis=0))
print("stable30 tilt", fmt(ev(w, reb="1D", full=False)), flush=True)
