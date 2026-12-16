import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import warnings; warnings.filterwarnings("ignore")
import importlib, pandas as pd, numpy as np
from opus.data import load_dev
from opus.engine import backtest
b = load_dev()
mod = importlib.import_module(sys.argv[1]); kw = eval(sys.argv[2]) if len(sys.argv)>2 else {}
w = mod.make_weights(b, **kw)
res = backtest(w, b, scale=0.46)
nav = res.nav; dd = nav/nav.cummax()-1
# top episodes
d = dd.resample("1D").min()
eps=[]; x=d.copy()
for _ in range(6):
    t = x.idxmin(); v=x.min()
    pk = nav[:t].idxmax()
    eps.append((str(pk)[:16], str(t)[:10], round(v,3)))
    x[(x.index>=pk.floor("D")-pd.Timedelta(days=5))&(x.index<=t+pd.Timedelta(days=30))]=0
for e in eps: print(e)
t = dd.idxmin(); pk = nav[:t].idxmax()
print("worst", pk, t, dd.min())
pos = res.positions if hasattr(res,'positions') else None
print(w.loc[pk:t].resample("1D").last().round(3).iloc[::3])
print(b.close.loc[pk:t].resample("1D").last().iloc[::3])
