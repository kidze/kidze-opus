import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import pandas as pd, numpy as np, time
from opus.data import load_dev
t=time.time()
bars = load_dev()
print(bars.index[0], bars.index[-1], bars.coins, len(bars.index), time.time()-t)
print(bars.listed.idxmax())
for rule in ["1h"]:
    d = bars.resample(rule)
    out = {"close": d.close, "volume": d.volume, "high": d.high, "low": d.low, "fund": d.funding_rate}
    pd.to_pickle(out, f"htf_{rule}.pkl")
    print(rule, d.close.shape, d.close.index[:2])
pd.to_pickle(bars.resample("1D").ext, "ext_1D.pkl")
print(bars.ext.columns.tolist())
