import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import pandas as pd, numpy as np
from opus.data import load_dev
b = load_dev()
print(b.index[0], b.index[-1], len(b))
print(b.listed.idxmax())
print(b.valid.mean())
d = b.resample("1D")
r = np.log(d.close).diff()
print(r.loc["2020":].std()*np.sqrt(365))
print(r.loc["2020":].corr().round(2))
for y in range(2020,2024):
    print(y, r.loc[str(y)].corr().values[np.triu_indices(6,1)].mean().round(2), (np.exp(r.loc[str(y)].sum())-1).round(2).to_dict())
