import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
v = [(X2["ndx"] > ma(X2["ndx"], 50)), (X2["vix"] < ma(X2["vix"], 20)),
     (X2["stable_usd"].pct_change(60) > 0), (X2["btc_mvrv"] > ma(X2["btc_mvrv"], 200))]
m1 = (sum(x.astype(float) for x in v) / 4)
rets = C.pct_change(fill_method=None)
vol = rets.rolling(30, min_periods=20).std()
volw = vol[vol.index.dayofweek == 0].reindex(C.index).ffill()
iv = (1 / volw).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
t = sum((C > ma(C, n)).astype(float) for n in (30, 40, 50, 60)).where(C.notna()) / 4
mon = C.index.dayofweek == 0
def realized_vt(w0, n=30, cap=2.0, weekly=True, tgt=0.2):
    pr = (w0.shift(1) * rets).sum(1)
    pv = pr.rolling(n, min_periods=20).std() * np.sqrt(365)
    if weekly: pv = pv[mon].reindex(C.index).ffill()
    k = (tgt / pv).clip(upper=cap).fillna(1)
    return w0.mul(k, axis=0)
def exante_vt(w0, n=30, cap=2.0, tgt=0.2):
    r = rets.fillna(0)
    out = pd.Series(np.nan, index=C.index)
    for i in np.where(mon)[0]:
        if i < n: continue
        S = r.iloc[i - n + 1:i + 1].cov().values
        ww = w0.iloc[i].fillna(0).values
        out.iloc[i] = np.sqrt(max(ww @ S @ ww, 1e-12) * 365)
    out = out.ffill()
    k = (tgt / out).clip(upper=cap).fillna(1)
    return w0.mul(k, axis=0)
def sh(r): print(r["name"], r["s"], r["cagr"], r["cal"], r["rec"], r["r25"], r["c2x"], r["lag1d"], r["yrs"])
for p in (1, 2):
    w0 = t.mul(m1 ** p, axis=0) * iv
    sh(report(w0, f"p{p} base", False))
    for n in (20, 30, 60):
        for cap in (1.5, 2.0, 3.0):
            sh(report(realized_vt(w0, n, cap), f"p{p} realVT n{n} cap{cap}", False))
    sh(report(realized_vt(w0, 30, 2.0, weekly=False), f"p{p} realVT daily n30 cap2", False))
    for cap in (2.0, 10.0):
        sh(report(exante_vt(w0, 30, cap), f"p{p} exanteVT n30 cap{cap}", False))
# also on EW trend-only (no macro) to see if VT alone does it
w0 = t * iv
sh(report(w0, "nomacro base", False)); sh(report(realized_vt(w0), "nomacro realVT", False))
