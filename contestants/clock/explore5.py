import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
d = bars.resample("1h")
lr = np.log(d.close/d.close.shift(1)).loc["2020-01-01":"2023-12-31"]
def prof(Lp,Ln):
    prev = lr.rolling(Lp).sum(); nxt = lr.rolling(Ln).sum().shift(-Ln)
    out=[]
    for h0 in range(24):
        m = lr.index.hour==h0
        s=(np.sign(prev[m])*nxt[m]).stack().dropna()
        yr=s.groupby(s.index.get_level_values(0).year).mean()*1e4
        tr=s.loc[:'2022']
        out.append((h0,tr.mean()*1e4,tr.mean()/(tr.std()/np.sqrt(len(tr))),*[yr.get(y) for y in (2020,2021,2022,2023)]))
    return pd.DataFrame(out,columns="h0 m t y20 y21 y22 y23".split()).round(1)
for Lp,Ln in ((12,4),(12,8),(24,8),(6,6)):
    print("Lp",Lp,"Ln",Ln); print(prof(Lp,Ln).to_string(index=False))
