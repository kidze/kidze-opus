import pandas as pd, numpy as np
ev=pd.read_pickle("ev.pkl"); ev=ev[(ev.year>=2020)&(ev.year<=2022)].copy()
ev["dr"]=ev.z48*ev.sig*np.sqrt(4)   # sig is 1h sigma in bp -> 4h
for lo,hi in [(0,300),(300,450),(450,600),(600,800),(800,1200),(1200,5000)]:
    s=ev[(-ev.dr>=lo)&(-ev.dr<hi)]
    print(lo,hi,len(s), s[["f12","f24","f48","f96"]].mean().round(0).tolist(), "median f48",s.f48.median().round(0), "win48",(s.f48>25).mean().round(2))
print(ev.dr.describe())
