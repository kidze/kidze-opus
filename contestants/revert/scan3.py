import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
for tf in ["15min","1h"]:
    d = bars.resample(tf); lc=np.log(d.close)
    r1 = lc.diff()
    n1 = {"15min":672,"1h":168}[tf]
    vol = r1.rolling(n1).std()
    vr = d.volume/d.volume.rolling(n1).median()
    for L in [1,2,4]:
        z = lc.diff(L)/(vol*np.sqrt(L))
        for H in ([1,2,4,8,16] if tf=="15min" else [1,2,4,8]):
            fwd = (lc.shift(-H)-lc)
            for thr in [3,4,5]:
              for vth in [0,3]:
                m = (z<-thr)&(vr>vth)
                m=m.loc[:"2022-12-31"]; f=fwd.loc[:"2022-12-31"][m].stack().dropna()
                if len(f)<40: continue
                # per year
                yrs = f.groupby(f.index.get_level_values(0).year).agg(['mean','count'])
                ys = " ".join(f"{y}:{r['mean']*1e4:.0f}({int(r['count'])//H})" for y,r in yrs.iterrows())
                print(tf,f"L{L} H{H} thr{thr} vol>{vth}: n={len(f)//H} mean={f.mean()*1e4:.0f}bp med={f.median()*1e4:.0f} | {ys}")
