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
for p in (0.5, 1, 2):
    for q in (1, 2):
        report((t ** q).mul(m ** p, axis=0) * iv, f"m^{p} t^{q}")
# vote leave-one-out
names = ["ndx", "vix", "stab", "mvrv"]
for i in range(4):
    mm = sum(x.astype(float) for j, x in enumerate(v) if j != i) / 3
    report(t.mul(mm, axis=0) * iv, f"drop {names[i]}")
# portfolio-level vol target on top (60d realized of strategy)
