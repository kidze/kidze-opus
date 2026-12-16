import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import pandas as pd, numpy as np
from opus.data import load_dev
b=load_dev(); h=b.resample("1h"); r=h.close.pct_change(fill_method=None)
r=r.loc["2020":]
m=r.mean(axis=1)
t=pd.DataFrame({"r":m,"h":m.index.hour,"y":m.index.year})
p=t.pivot_table(index="h",columns="y",values="r",aggfunc="mean")*1e4
p["all"]=t.groupby("h").r.mean()*1e4; p["t"]=t.groupby("h").r.mean()/t.groupby("h").r.std()*np.sqrt(t.groupby("h").r.count())
print(p.round(1).to_string())
t["dow"]=m.index.dayofweek
print((t.pivot_table(index="dow",columns="y",values="r",aggfunc="mean")*1e4*24).round(1))
