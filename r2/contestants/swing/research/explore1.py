import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet"); f = pd.read_parquet("h_fund.parquet")
r = np.log(c).diff()
r = r[r.index >= "2020-01-01"]
yr = r.index.year
print("== hour-of-day mean ret bps (equal-weight basket), by year")
bk = r.mean(axis=1)
t = bk.groupby([r.index.hour, yr]).mean().unstack()*1e4
t["all"] = bk.groupby(r.index.hour).mean()*1e4
t["tstat"] = bk.groupby(r.index.hour).mean()/ (bk.groupby(r.index.hour).std()/np.sqrt(bk.groupby(r.index.hour).count()))
print(t.round(1))
print("== day-of-week mean daily ret bps by year")
d = bk.groupby(r.index.floor("D")).sum()
t2 = d.groupby([d.index.dayofweek, d.index.year]).mean().unstack()*1e4
print(t2.round(0))
# coinbase premium
prem = (ext["cb_btc"]/c["btc"]-1)
prem = prem[prem.index>="2020-01-01"]
fr = {}
for hz in [1,4,8,24]:
    fr[hz] = (np.log(c["btc"]).shift(-hz) - np.log(c["btc"]))
print("== Coinbase premium (bps) deciles -> BTC fwd ret bps")
df = pd.DataFrame({"prem":prem*1e4, **{f"f{h}":fr[h].reindex(prem.index)*1e4 for h in fr}}).dropna()
df["q"] = pd.qcut(df.prem, 10, labels=False)
print(df.groupby("q").mean().round(1))
for y in range(2020,2026):
    s = df[df.index.year==y]
    print(y, s.groupby(pd.qcut(s.prem,5,labels=False))[["prem","f8","f24"]].mean().round(1).T.values.tolist())
# premium change (z vs rolling)
pz = (prem - prem.rolling(24*7).mean())/prem.rolling(24*7).std()
df["pz"]=pz.reindex(df.index)
df2=df.dropna()
print("== premium z (vs 7d) quintile -> fwd")
print(df2.groupby(pd.qcut(df2.pz,10,labels=False))[["pz","f1","f4","f8","f24"]].mean().round(1))
