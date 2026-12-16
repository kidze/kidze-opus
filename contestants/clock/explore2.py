import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
d = bars.resample("1h")
r = np.log(d.close/d.open).loc["2020-01-01":"2023-12-31"]
# per-coin hourly; scan windows start s length L (hours); long return in window per day
rows=[]
for s in range(24):
  for L in range(1,13):
    # window return for each day: sum of hours s..s+L-1 (can wrap into next day) -> use rolling sum aligned
    rs = r.rolling(L).sum().shift(-(L-1))  # at index t: sum of t..t+L-1
    x = rs[rs.index.hour==s]
    x = x.mean(axis=1).dropna()  # eq-weight coins
    yr = x.groupby(x.index.year).mean()*1e4
    tr = x.loc[:'2022'] 
    t = tr.mean()/(tr.std()/np.sqrt(len(tr)))
    rows.append((s,L,tr.mean()*1e4,t,*[yr.get(y,np.nan) for y in (2020,2021,2022,2023)]))
df=pd.DataFrame(rows,columns="s L m_bps t y20 y21 y22 y23".split())
df['absT']=df.t.abs()
print(df.sort_values('absT',ascending=False).head(30).round(1).to_string())
