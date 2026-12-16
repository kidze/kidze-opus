import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet")
lr = np.log(c); bk = lr.mean(axis=1)
# daily at 00:00 UTC decision (row hour 23 = hour closing 00:00)
D = pd.DataFrame({"bk":bk, "spx":np.log(ext.spx), "vix":ext.vix, "fng":ext.fng, "btc":lr.btc})[lambda d: d.index.hour==23]
D["f24"] = D.bk.shift(-1)-D.bk; D["f72"]=D.bk.shift(-3)-D.bk
D["spx_r"] = D.spx.diff(); D["spx_new"] = D.spx.diff()!=0
D["vix_c"] = D.vix.diff()
D["b24"] = D.bk.diff()
D = D[D.index>="2020-01-01"]
S = D[D.spx_new]
print("SPX day ret quintile -> crypto next 24h bps by year")
for y in range(2020,2026):
    s=S[S.index.year==y]; print(y, (s.groupby(pd.qcut(s.spx_r,5,labels=False)).f24.mean()*1e4).round(0).tolist())
print("crypto-minus-spx gap (crypto 24h ret - spx ret) quintile -> next 24h")
S["gap"]=S.b24-S.spx_r
for y in range(2020,2026):
    s=S[S.index.year==y]; print(y, (s.groupby(pd.qcut(s.gap,5,labels=False)).f24.mean()*1e4).round(0).tolist())
print("FNG quintile -> next 72h")
for y in range(2020,2026):
    s=D[D.index.year==y].dropna(subset=["fng"]); print(y, (s.groupby(pd.qcut(s.fng,5,labels=False,duplicates='drop')).f72.mean()*1e4).round(0).tolist())
print("weekday of decision -> f24 all years:", (D.groupby(D.index.dayofweek).f24.mean()*1e4).round(0).tolist())
