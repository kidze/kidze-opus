import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
for tf in ["15min","1h"]:
    d = bars.resample(tf); lc=np.log(d.close)
    r1 = lc.diff()
    n1 = {"15min":672,"1h":168}[tf]
    vol = r1.rolling(n1).std()
    sma = d.close.rolling(24*7*4 if tf=="1h" else 96*28).mean()
    for L in [1,4]:
        z = lc.diff(L)/(vol*np.sqrt(L))
        for H in ([1,4,16] if tf=="15min" else [1,2,4,8]):
            fwd = -(lc.shift(-H)-lc)   # short pnl
            for thr in [4,5]:
              for filt in ["all","below sma"]:
                m = (z>thr)
                if filt!="all": m = m & (d.close<sma)
                m=m.loc[:"2022-12-31"]; f=fwd.loc[:"2022-12-31"][m].stack().dropna()
                if len(f)<40: continue
                yrs = f.groupby(f.index.get_level_values(0).year).agg(['mean','count'])
                ys = " ".join(f"{y}:{r['mean']*1e4:.0f}({int(r['count'])//H})" for y,r in yrs.iterrows())
                print(tf,f"L{L} H{H} thr{thr} {filt}: n={len(f)//H} mean={f.mean()*1e4:.0f}bp | {ys}")
