from ev2 import *
from core import ratio_weights
w = ratio_weights(B, reb_h=48, hyst=0.25)
sc = scale_for_dd(w,B,rebalance="1D",end=pd.Timestamp("2023-01-01",tz="UTC"))
r = backtest(w,B,fee=0.001,scale=sc,rebalance="1D"); nav=r.nav
dd = nav/nav.cummax()-1
print('full dev dd', dd.min(), dd.idxmin(), 'scale', sc)
# monthly
m = nav.resample('ME').last().pct_change()
print((m*100).round(1).to_string())
# worst drawdown episodes
dm = dd.resample('ME').min()
print((dm*100).round(1).to_string())
