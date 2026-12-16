from lib import *
import time
from opus.engine import backtest
b = bars()
w = pd.DataFrame(0.0, index=b.index, columns=b.coins)
d = b.resample("1D"); up=(d.close>d.close.rolling(100).mean()).astype(float)
w = d.to_5m(up)*0.3
t=time.time(); r=backtest(w,b,end=pd.Timestamp("2023-01-01",tz="UTC")); print(time.time()-t)
t=time.time(); r=backtest(w,b,end=pd.Timestamp("2023-01-01",tz="UTC")); print(time.time()-t)
m=r.metrics(); print({k:m[k] for k in ['cagr','max_dd','calmar','n_trades']}); print(time.time()-t)
