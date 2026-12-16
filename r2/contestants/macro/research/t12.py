import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
v = [(X2["ndx"] > ma(X2["ndx"], 50)), (X2["vix"] < ma(X2["vix"], 20)),
     (X2["stable_usd"].pct_change(60) > 0), (X2["btc_mvrv"] > ma(X2["btc_mvrv"], 200))]
m = sum(x.astype(float) for x in v) / 4
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
volw = vol[vol.index.dayofweek == 0].reindex(C.index).ffill()
t = sum((C > ma(C, n)).astype(float) for n in (30, 40, 50, 60)).where(C.notna()) / 4
for cs in (COINS, ["btc", "eth"], ["btc", "eth", "sol"], ["xrp", "ada", "doge"]):
    ivv = (1 / volw[cs]).where(C[cs].notna()); ivv = ivv.div(ivv.sum(1), axis=0)
    w = (t[cs].mul(m ** 2, axis=0) * ivv).reindex(columns=COINS).fillna(0)
    report(w, f"{cs} m2")
    ew = C[cs].notna().astype(float).div(C[cs].notna().sum(1), axis=0)
    report((t[cs].mul(m ** 2, axis=0) * ew).reindex(columns=COINS).fillna(0), f"{cs} m2 EW")
