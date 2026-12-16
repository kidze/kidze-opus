import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
def M(f=1.0):
    v = [(X2["ndx"] > ma(X2["ndx"], int(50*f))), (X2["vix"] < ma(X2["vix"], int(20*f))),
         (X2["stable_usd"].pct_change(int(60*f)) > 0), (X2["btc_mvrv"] > ma(X2["btc_mvrv"], int(200*f)))]
    return sum(x.astype(float) for x in v) / 4
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
volw = vol[vol.index.dayofweek == 0].reindex(C.index).ffill()
iv = (1 / volw).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
rows = []
for ns in ((20, 30, 40), (30, 40, 50), (40, 50, 60), (50, 60, 70), (60, 80, 100), (30, 50, 70, 100)):
    t = sum((C > ma(C, n)).astype(float) for n in ns).where(C.notna()) / len(ns)
    for f in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0):
        r = report(t.mul(M(f) ** 2, axis=0) * iv, f"{ns} f{f}", False); rows.append(r)
df = pd.DataFrame(rows)
print(df[["name", "cal", "rec", "cagr", "r25", "c2x", "lag1d", "yrs"]].to_string(index=False))
