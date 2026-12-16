import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
d = bars.resample("1h")
lr = np.log(d.close/d.close.shift(1))
print(lr.isna().groupby(lr.index.year).sum())
print(lr[lr.isna().any(axis=1)].index[-5:])
print(d.close.tail(3)); print(bars.close.tail(3))
print(np.isinf(lr).sum())
