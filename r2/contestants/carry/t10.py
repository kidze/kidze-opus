import warnings; warnings.filterwarnings("ignore")
import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
B = load_dev()
for off in ("0h","6h","12h","18h"):
    C = B.close.resample("24h", origin=pd.Timestamp("2019-01-01",tz="UTC")+pd.Timedelta(off)).last()
    R = C.pct_change(fill_method=None)
    F = B.funding_rate.resample("24h", origin=pd.Timestamp("2019-01-01",tz="UTC")+pd.Timedelta(off)).mean()
    listed = C.notna()
    def xs_z(sig):
        s = sig.where(listed); rk = s.rank(axis=1); n = s.notna().sum(axis=1)
        return rk.sub((n+1)/2, axis=0).div(n, axis=0)
    m = sum(xs_z(C.pct_change(L,fill_method=None)) for L in (20,30,45))/3
    c = sum(-xs_z(F.rolling(L).mean()) for L in (7,14,30))/3
    s = (m+0.75*c).ewm(span=3,min_periods=1).mean(); w = s.div(s.abs().sum(axis=1),axis=0).fillna(0)
    p = w.shift(1).fillna(0)
    r = (p*R.fillna(0)).sum(axis=1) - (p*(F*3).fillna(0)).sum(axis=1) - 0.001*w.diff().abs().sum(axis=1).shift(1).fillna(0)
    r = r[r.index>="2020-01-01"]
    sh = r.mean()/r.std()*np.sqrt(365); r2=r[r.index>="2024-01-01"]; sh2=r2.mean()/r2.std()*np.sqrt(365)
    print(off, f"Sh {sh:.2f} 24+ Sh {sh2:.2f}", " ".join(f"{v:+.0%}" for v in r.groupby(r.index.year).apply(lambda x:(1+x).prod()-1).values))
