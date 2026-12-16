import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
v = [(X2["ndx"] > ma(X2["ndx"], 50)), (X2["vix"] < ma(X2["vix"], 20)),
     (X2["stable_usd"].pct_change(60) > 0), (X2["btc_mvrv"] > ma(X2["btc_mvrv"], 200))]
m = sum(x.astype(float) for x in v) / 4
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
volw = vol[vol.index.dayofweek == 0].reindex(C.index).ffill()
iv = (1 / volw).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
t = sum((C > ma(C, n)).astype(float) for n in (40, 50, 60)).where(C.notna()) / 3
for p in (1.5, 2, 3):
    for q in (1, 1.5, 2, 3):
        r = report((t ** q).mul(m ** p, axis=0) * iv, f"m^{p} t^{q}", False); print(r["name"], r["cal"], r["rec"], r["cagr"], r["c2x"], r["lag1d"], r["yrs"])
prem = X2["cb_btc"] / C["btc"] - 1
for zn in (14, 30):
    z = ((ma(prem, 3) - ma(prem, zn)) / prem.rolling(zn).std()).clip(-1, 1).fillna(0)
    for k in (0.25, 0.5):
        r = report(t.mul(m * (1 + k * z), axis=0) * iv, f"prem tilt z{zn} k{k}", False); print(r["name"], r["cal"], r["rec"], r["cagr"], r["c2x"], r["lag1d"], r["yrs"])
