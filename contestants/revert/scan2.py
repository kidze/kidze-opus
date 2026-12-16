import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
for tf in ["1h","4h"]:
    d = bars.resample(tf); lc=np.log(d.close)
    r1 = lc.diff()
    mkt = r1.mean(axis=1)
    rel1 = r1.sub(mkt,axis=0)
    for L in ([1,3,6,12,24,72] if tf=="1h" else [1,3,6,18]):
        relL = rel1.rolling(L).sum()
        sd = rel1.rolling(500).std()*np.sqrt(L)
        z = relL/sd
        for H in ([3,12,48] if tf=="1h" else [1,3,6,18]):
            fr = (lc.shift(-H)-lc); fr = fr.sub(fr.mean(axis=1),axis=0)
            out=[]
            for thr in [1.5,2,3]:
                zz=z.loc[:"2022-12-31"]; ff=fr.loc[:"2022-12-31"]
                lo = ff[zz<-thr].stack().dropna(); hi=ff[zz>thr].stack().dropna()
                out.append(f"{thr}: long-lag n={len(lo)//H} {lo.mean()*1e4:.0f} | short-lead n={len(hi)//H} {-hi.mean()*1e4:.0f}")
            print(tf,f"L{L} H{H}", " || ".join(out))
