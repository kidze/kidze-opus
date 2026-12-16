import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import time, numpy as np, pandas as pd
t=time.time()
from opus.data import load_dev
from opus.engine import backtest
bars=load_dev(); print("load",time.time()-t, bars.close.shape, bars.close.index[0], bars.close.index[-1])
print(bars.close.apply(lambda s:s.first_valid_index()))
print(list(bars.ext.columns))
t=time.time(); d=bars.resample("1D"); print("resample",time.time()-t)
w=d.to_5m(np.sign(d.close/d.close.rolling(50).mean()-1)/6).fillna(0)
t=time.time(); r=backtest(w,bars,rebalance="1D"); print("bt",time.time()-t)
t=time.time(); r=backtest(w,bars,rebalance="1D"); m=r.metrics(); print("bt2",time.time()-t, m['cagr'],m['max_dd'])
