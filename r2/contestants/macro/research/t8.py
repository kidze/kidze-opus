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
for ns in ((40, 50, 60), (20, 30, 40), (30, 50, 70)):
    up = sum((C > ma(C, n)).astype(float) for n in ns).where(C.notna()) / 3
    dn = sum((C < ma(C, n)).astype(float) for n in ns).where(C.notna()) / 3
    L = up.mul(m, axis=0) * iv
    report(L, f"{ns} long")
    for sk in (0.5, 1.0):
        report(L - sk * dn.mul(1 - m, axis=0) * iv, f"{ns} short*(1-m) k{sk}")
        report(L - sk * dn.mul((m <= 0.25).astype(float), axis=0) * iv, f"{ns} short m<=.25 k{sk}")
        report(L - sk * (dn == 1).astype(float).mul((m == 0).astype(float), axis=0) * iv, f"{ns} short m==0 alldn k{sk}")
