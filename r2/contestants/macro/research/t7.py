import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
FRd = D["fr"]  # last settled at day close
base = [(X2["ndx"] > ma(X2["ndx"], 50)), (X2["vix"] < ma(X2["vix"], 20)),
        (X2["stable_usd"].pct_change(60) > 0), (X2["btc_mvrv"] > ma(X2["btc_mvrv"], 200))]
prem = X2["cb_btc"] / C["btc"] - 1
extra = {"none": None, "prem7>0": ma(prem, 7) > 0, "prem14>0": ma(prem, 14) > 0, "fng30>ma90": ma(X2["fng"], 30) > ma(X2["fng"], 90),
         "spx>ma20": X2["spx"] > ma(X2["spx"], 20), "act7>ma30": ma(X2["btc_active"], 7) > ma(X2["btc_active"], 30),
         "real<ma20": (X2["ust10y"] - X2["be10y"]) < ma(X2["ust10y"] - X2["be10y"], 20)}
t = sum((C > ma(C, n)).astype(float) for n in (40, 50, 60)).where(C.notna()) / 3
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
volw = vol[vol.index.dayofweek == 0].reindex(C.index).ffill()
iv = (1 / volw).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
for k, e in extra.items():
    v = base + ([e] if e is not None else [])
    m = sum(x.astype(float) for x in v) / len(v)
    report(t.mul(m, axis=0) * iv, "+" + k)
m = sum(x.astype(float) for x in base) / 4
fr7 = FRd.rolling(7, min_periods=3).mean()
print(FRd.describe().T)
for th in (0.0002, 0.0003, 0.0005):
    crowd = (fr7 > th).astype(float)
    report(t.mul(m, axis=0) * iv * (1 - 0.5 * crowd), f"fund7>{th} half")
    report(t.mul(m, axis=0) * iv * (1 - crowd), f"fund7>{th} zero")
