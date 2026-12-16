import warnings; warnings.filterwarnings("ignore")
exec(open("t14.py").read().split("def sh(r)")[0])
def sh(r): print(r["name"], r["s"], r["cagr"], r["cal"], r["rec"], r["r25"], r["c2x"], r["lag1d"], r["yrs"])
def vt(w0, n=30, cap=2.0, day=0, smooth=0, tgt=0.2):
    pr = (w0.shift(1) * rets).sum(1)
    pv = pr.rolling(n, min_periods=20).std() * np.sqrt(365)
    if day is not None: pv = pv[C.index.dayofweek == day].reindex(C.index).ffill()
    k = (tgt / pv).clip(upper=cap).fillna(1)
    if smooth: k = k.rolling(smooth, min_periods=1).mean()
    return w0.mul(k, axis=0)
for p in (1, 2):
    w0 = t.mul(m1 ** p, axis=0) * iv
    for day in range(7):
        sh(report(vt(w0, 30, 2.0, day), f"p{p} n30 cap2 day{day}", False))
    for sm in (7, 14):
        sh(report(vt(w0, 30, 2.0, None, sm), f"p{p} n30 cap2 daily smooth{sm}", False))
        sh(report(vt(w0, 45, 2.0, None, sm), f"p{p} n45 cap2 daily smooth{sm}", False))
