import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
d=bars.resample("1D"); c=d.close; lc=np.log(c)
sig=lc.diff().rolling(60).std()
for L in [1,3,7]:
    z=lc.diff(L)/(sig*np.sqrt(L))
    for H in [1,3,7,14]:
        fwd=lc.shift(-H)-lc
        for thr in [2,2.5,3]:
            for side in ["dn","up"]:
                m=(z<-thr) if side=="dn" else (z>thr)
                m=m.loc["2020":"2022"]; f=fwd.loc["2020":"2022"][m].stack().dropna()
                if len(f)<25: continue
                f2=f if side=="dn" else -f
                yrs=f2.groupby(f2.index.get_level_values(0).year).agg(['mean','count'])
                ys=" ".join(f"{y}:{r['mean']*1e4:.0f}({int(r['count'])})" for y,r in yrs.iterrows())
                print(f"L{L} H{H} thr{thr} {side}: n={len(f2)//max(1,H//2)} mean={f2.mean()*1e4:.0f}bp | {ys}")
