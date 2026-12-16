import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
c = pd.read_parquet("h_close.parquet"); f = pd.read_parquet("h_fund.parquet")
lr = np.log(c); R = lr.diff().shift(-1); coins=list(c.columns)
def ev(P, label, cost=0.001):
    P = P.where(c.notna(),0).fillna(0); out=[]
    for cs in [cost,2*cost]:
        pnl = (P*R).sum(axis=1) - P.diff().abs().sum(axis=1)*cs
        pnl = pnl[pnl.index>="2020-01-01"]
        out.append(pnl.mean()/pnl.std()*np.sqrt(8760))
        if cs==cost: yr=pnl.groupby(pnl.index.year).sum().round(2).tolist()
    print(f"{label:34s} sh {out[0]:.2f} 2x {out[1]:.2f} yr {yr}")
for L in [24, 72, 168, 336]:
    for Hh in [24, 72]:
        past = lr - lr.shift(L)
        dm = past.sub(past.mean(axis=1), axis=0)
        P = dm.div(dm.abs().sum(axis=1), axis=0)
        P = P[(np.arange(len(P)) % Hh)==0].reindex(P.index).ffill()
        ev(P, f"XS MOM L{L} H{Hh}")
# funding settlement windows: basket ret per hour relative to settlement, by funding sign
bk = R.mean(axis=1); fm = f.mean(axis=1)
df = pd.DataFrame({"r":bk, "f":fm, "h":R.index.hour}); df=df[df.index>="2020-01-01"]
df["hi"] = df.f > df.f.rolling(24*30).quantile(0.8)
print((df.groupby(["h","hi"]).r.mean().unstack()*1e4).round(1).T)
