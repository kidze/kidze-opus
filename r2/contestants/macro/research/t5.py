import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
X2 = X.ffill()
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
iv = (1 / vol).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
def M(f=1.0, use_mvrv=True, use_fng=False):
    v = [(X2["ndx"] > ma(X2["ndx"], int(50*f))), (X2["vix"] < ma(X2["vix"], int(20*f))),
         (X2["stable_usd"].pct_change(int(60*f)) > 0)]
    if use_mvrv: v.append(X2["btc_mvrv"] > ma(X2["btc_mvrv"], int(200*f)))
    if use_fng: v.append(ma(X2["fng"], 30) > ma(X2["fng"], 90))
    return sum(x.astype(float) for x in v) / len(v)
def T(ns): return sum((C > ma(C, n)).astype(float) for n in ns).where(C.notna()) / len(ns)
rows=[]
for tn, ns in (("50", (50,)), ("30-70", (30, 40, 50, 60, 70)), ("20-100", (20, 35, 50, 70, 100)), ("40-60", (40, 50, 60))):
    t = T(ns)
    for f in (0.6, 1.0, 1.5):
        for mv in (True, False):
            m = M(f, mv)
            for wn, w in (("EW", t.mul(m, axis=0) / 6), ("IV", t.mul(m, axis=0) * iv)):
                r = report(w, f"T{tn} f{f} mvrv{int(mv)} {wn}", False); rows.append(r)
df = pd.DataFrame(rows); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(df.to_string(index=False))
