import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
tf="1h"
d = bars.resample(tf); c=d.close; lc=np.log(c)
ret = lc.diff()
vol = ret.rolling(168).std()
for L in [1,3,6,12,24,72]:
    z = lc.diff(L)/(vol*np.sqrt(L))
    for H in [3,12,48]:
        fwd = (lc.shift(-H)-lc).loc[:"2022-12-31"]
        zz = z.loc[:"2022-12-31"]
        out=[]
        for thr in [2,3,4]:
            for nm,m in [("dn",zz<-thr),("up",zz>thr)]:
                f = fwd[m].stack().dropna()
                # de-overlap roughly: n/H
                s = 1 if nm=="dn" else -1
                out.append(f"{thr}{nm} n={len(f)//H} {s*f.mean()*1e4:.0f}bp")
        print(f"L{L} H{H}:", " | ".join(out), f"| unc {fwd.stack().dropna().mean()*1e4:.1f}")
