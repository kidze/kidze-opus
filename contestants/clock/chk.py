import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
v = bars.valid
print(v.groupby(v.index.year).mean().round(4))
print(bars.close.notna().groupby(v.index.year).mean().round(3))
d = bars.resample("1h")
lr = np.log(d.close/d.close.shift(1))
print((lr==0).groupby(lr.index.year).mean().round(3))
print(lr.abs().groupby(lr.index.year).max().round(2))
# gaps
for c in bars.coins:
    x=~v[c]; 
    runs=(x!=x.shift()).cumsum()
    g=x.groupby(runs).agg(['first','size']); g=g[g['first']]
    print(c, g['size'].sort_values().tail(5).values*5/60,'h gaps; n gaps',len(g))
