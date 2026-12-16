import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
d = bars.resample("1h")
lr = np.log(d.close/d.close.shift(1))  # hourly close-to-close return, index=hour open
lr = lr.loc["2020-01-01":"2023-12-31"]
# pair (prev block of Lp hours ending at h0, next block Ln hours starting at h0) for each start-hour h0
rows=[]
for Lp in (2,4,8,12,24):
  for Ln in (2,4,8):
    prev = lr.rolling(Lp).sum()                # sum of hours t-Lp+1..t  (known at close of hour t)
    nxt  = lr.rolling(Ln).sum().shift(-Ln)     # sum of hours t+1..t+Ln
    for h0 in range(0,24,2):
        m = (lr.index.hour==h0)
        p = prev[m]; n = nxt[m]
        # standardize per coin by rolling vol of prev? use sign-pooled: signal = sign(prev)*next
        s = (np.sign(p)*n).stack().dropna()
        yr = s.groupby(s.index.get_level_values(0).year).mean()*1e4
        t = s.loc[:'2022'].mean()/ (s.loc[:'2022'].std()/np.sqrt(len(s.loc[:'2022'])))
        rows.append((Lp,Ln,h0,s.loc[:'2022'].mean()*1e4,t,*[yr.get(y,np.nan) for y in (2020,2021,2022,2023)]))
df=pd.DataFrame(rows,columns="Lp Ln h0 m t y20 y21 y22 y23".split())
df['a']=df.t.abs()
print(df.sort_values('a',ascending=False).head(25).round(1).to_string())
print(df.groupby(['Lp','Ln'])[['m','t']].mean().round(2))
