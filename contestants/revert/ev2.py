import pandas as pd, numpy as np
ev=pd.read_pickle("ev.pkl"); ev=ev[(ev.year>=2020)&(ev.year<=2022)]
print(len(ev))
for col in ["z48","z12","z288","t30","t100","vr","sig"]:
    q=pd.qcut(ev[col],5,duplicates="drop")
    g=ev.groupby(q,observed=True)[["f12","f24","f48","f96"]].agg("mean").round(0)
    g["n"]=ev.groupby(q,observed=True).size()
    print(col); print(g)
