import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
print(bars.index[0], bars.index[-1], len(bars))
d = bars.resample("1h")
r = np.log(d.close/d.close.shift(1))   # return of hour bar (open->... close-to-close)
r = np.log(d.close/d.open)
r = r.loc["2020-01-01":"2022-12-31"]
hr = r.groupby(r.index.hour).mean()*1e4
print("mean bps per hour (UTC) by coin, 2020-22"); print(hr.round(1))
t = r.groupby(r.index.hour).mean()/ (r.groupby(r.index.hour).std()/np.sqrt(r.groupby(r.index.hour).count()))
print("t-stats"); print(t.round(1))
# per year, pooled eq-weight across coins
rp = r.mean(axis=1)
py = rp.groupby([rp.index.year, rp.index.hour]).mean().unstack(0)*1e4
print(py.round(1))
