import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
ALT=["sol","xrp","ada","doge"]
for tf,n1 in [("15min",672),("1h",168)]:
    d = bars.resample(tf)
    c=d.close[ALT]; o=d.open[ALT]; h=d.high[ALT]; l=d.low[ALT]
    lc=np.log(c); r1=lc.diff(); sig=r1.rolling(n1).std()
    wick=(np.minimum(o,c)-l)/c           # lower wick fraction
    rng=(h-l)/c
    ret_prev = np.log(c).diff(4)         # last 4 bars
    for H in [1,2,4,8]:
        fwd=(lc.shift(-H)-lc)
        for wthr in [0.03,0.05,0.08]:
            for need_dn in [0, 1]:
                m=(wick>wthr)
                if need_dn: m = m & (ret_prev< -0.05)
                m=m.loc["2020":"2022"]; f=fwd.loc["2020":"2022"][m].stack().dropna()
                if len(f)<30: continue
                yrs=f.groupby(f.index.get_level_values(0).year).agg(['mean','count'])
                ys=" ".join(f"{y}:{r['mean']*1e4:.0f}({int(r['count'])//H})" for y,r in yrs.iterrows())
                print(tf,f"H{H} wick>{wthr} dn5={need_dn}: n={len(f)//H} mean={f.mean()*1e4:.0f} med={f.median()*1e4:.0f} | {ys}")
