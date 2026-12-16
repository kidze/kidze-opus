import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import swing_premium as sp
from opus.data import load_dev
bars = load_dev(); h = bars.resample("1h")
c = h.close; R = np.log(c).diff().shift(-1); f = h.funding_rate
E = sp.signal(h)
br = R.mean(axis=1)
g = (E*br)  # gross pnl per unit, basket
df = pd.DataFrame({"g":g, "E":E, "f":f.mean(axis=1), "wk":E.index.dayofweek>=5, "hr":E.index.hour}).dropna()
df = df[df.index>="2020-01-01"]
df["fq"] = pd.qcut(df.f.rank(method="first"), 5, labels=False)
print("gross pnl bps/hr by funding quintile & sign of E")
df["side"]=np.sign(df.E)
print((df.groupby(["fq","side"]).g.mean()*1e4).unstack().round(2))
print("by hour of day (bps/hr):", (df.groupby("hr").g.mean()*1e4).round(2).tolist())
print("weekend vs weekday:", (df.groupby("wk").g.mean()*1e4).round(2).tolist())
df["y"]=df.index.year
print("by year, |E| bucket", (df.groupby(["y", pd.cut(df.E.abs(),[-.01,.3,.7,1.01])]).g.mean()*1e4).unstack().round(2))
