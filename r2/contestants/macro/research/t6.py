import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
def M():
    v = [(X2["ndx"] > ma(X2["ndx"], 50)), (X2["vix"] < ma(X2["vix"], 20)),
         (X2["stable_usd"].pct_change(60) > 0), (X2["btc_mvrv"] > ma(X2["btc_mvrv"], 200))]
    return sum(x.astype(float) for x in v) / len(v)
def T(ns): return sum((C > ma(C, n)).astype(float) for n in ns).where(C.notna()) / len(ns)
m = M(); t = T((40, 50, 60))
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
volw = vol[vol.index.dayofweek == 0].reindex(C.index).ffill()
for nm, v in (("dailyvol", vol), ("weeklyvol", volw)):
    iv = (1 / v).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
    w = t.mul(m, axis=0) * iv
    report(w, nm)
    report((w * 200).round() / 200, nm + " q")
w = t.mul(m, axis=0) * ((1 / volw).where(C.notna()).pipe(lambda x: x.div(x.sum(1), axis=0)))
s = size(w); nav = sim(w, s)
for a, b in (("2020-01-01", "2022-12-31"), ("2023-01-01", "2025-12-16"), ("2022-01-01", "2025-12-16")):
    n2 = nav[(nav.index >= pd.Timestamp(a, tz="UTC")) & (nav.index <= pd.Timestamp(b, tz="UTC"))]
    print(a, b, [round(x, 3) for x in calmar(n2 / n2.iloc[0])])
print("per coin (trend x macro, own size):")
for c in COINS:
    wc = pd.DataFrame(0.0, index=C.index, columns=COINS); wc[c] = (t[c] * m)
    r1 = report(wc, c + " tx m", False); wt = pd.DataFrame(0.0, index=C.index, columns=COINS); wt[c] = t[c]
    r2 = report(wt, c + " t only", False)
    print(c, "macro:", r1["cal"], r1["rec"], r1["yrs"], "| trend only:", r2["cal"], r2["rec"])
# no-trend: macro x buyhold IV
print("macro only (no coin trend):"); report(C.notna().astype(float).mul(m, axis=0) / 6, "macro only EW")
