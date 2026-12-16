import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import time, pandas as pd, numpy as np
t=time.time()
from opus.data import load_dev
b=load_dev()
print("load",time.time()-t, b.index[0], b.index[-1], len(b))
print(b.ext.columns.tolist())
for rule in ["1D","4h"]:
    d=b.resample(rule)
    pd.to_pickle(dict(close=d.close,high=d.high,low=d.low,vol=d.volume,fr=d.funding_rate,ext=d.ext,nvalid=d.nvalid), f"htf_{rule}.pkl")
print("done",time.time()-t)
