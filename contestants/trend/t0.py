import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import time
from opus.data import load_dev
from opus.engine import backtest
bars = load_dev()
print(bars.index[0], bars.index[-1], len(bars.index), bars.coins)
print(bars.close.notna().idxmax())
print(bars.valid.mean())
d=bars.resample("1D")
print(d.close.head(3), d.close.tail(2))
import pandas as pd
t=time.time()
w=pd.DataFrame(0.0,index=bars.index,columns=bars.coins)
w["btc"]=d.to_5m((d.close["btc"]>d.close["btc"].rolling(100).mean()).astype(float)).fillna(0)
r=backtest(w,bars)
print(time.time()-t); print(r.metrics())
