import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
v = [(X2["ndx"] > ma(X2["ndx"], 50)), (X2["vix"] < ma(X2["vix"], 20)),
     (X2["stable_usd"].pct_change(60) > 0), (X2["btc_mvrv"] > ma(X2["btc_mvrv"], 200))]
m = (sum(x.astype(float) for x in v) / 4) ** 2
rets = C.pct_change(fill_method=None)
vol = rets.rolling(30, min_periods=20).std()
volw = vol[vol.index.dayofweek == 0].reindex(C.index).ffill()
iv = (1 / volw).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
t = sum((C > ma(C, n)).astype(float) for n in (30, 40, 50, 60)).where(C.notna()) / 4
report(t.mul(m, axis=0) * iv, "primary")
# vol target per coin (not normalized)
for tv in (0.5,):
    vt = (tv / (volw * np.sqrt(365))).clip(upper=1.0) / 6
    report(t.mul(m, axis=0) * vt, f"voltarget{tv}")
# BTC gate for alts
bt = t["btc"]
g = t.copy(); 
for c in COINS:
    if c != "btc": g[c] = t[c] * (bt > 0).astype(float)
report(g.mul(m, axis=0) * iv, "btc-gate alts")
g2 = t.copy()
for c in COINS:
    if c != "btc": g2[c] = t[c] * (0.5 + 0.5 * bt)
report(g2.mul(m, axis=0) * iv, "btc-tilt alts")
# portfolio-level vol target on primary
w0 = t.mul(m, axis=0) * iv
pr = (w0.shift(1) * rets).sum(1)
pv = pr.rolling(30, min_periods=20).std() * np.sqrt(365)
pvw = pv[pv.index.dayofweek == 0].reindex(C.index).ffill()
for tgt in (0.2, 0.3):
    k = (tgt / pvw).clip(upper=2.0).fillna(1)
    report(w0.mul(k, axis=0), f"port voltarget {tgt}")
