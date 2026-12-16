import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
volw = vol[vol.index.dayofweek == 0].reindex(C.index).ffill()
iv = (1 / volw).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
def hold(sig, n):  # long for n days after a signal day
    return sig.astype(float).rolling(n, min_periods=1).max()
def sh(r): print(r["name"], r["s"], r["cagr"], r["cal"], r["rec"], r["r25"], r["c2x"], r["lag1d"], r["tpw"], r["yrs"])
f = X2["fng"]
for th in (10, 15, 20, 25):
    for n in (7, 14, 30):
        g = hold(f <= th, n)
        sh(report(iv.mul(g, axis=0), f"fear<={th} hold{n}", False))
dd30 = C["btc"] / C["btc"].rolling(30).max() - 1
for th in (-0.2, -0.3):
    for n in (14, 30):
        sh(report(iv.mul(hold(dd30 <= th, n), axis=0), f"btc dd30<={th} hold{n}", False))
vs = X2["vix"] / ma(X2["vix"], 50)
for th in (1.3, 1.5):
    for n in (14, 30):
        sh(report(iv.mul(hold(vs >= th, n), axis=0), f"vix spike>={th} hold{n}", False))
mv = X2["btc_mvrv"]
for th in (1.0, 1.2):
    sh(report(iv.mul((mv < th).astype(float), axis=0), f"mvrv<{th} long", False))
