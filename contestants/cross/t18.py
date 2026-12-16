import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
from evalfull import *
import lab
m = load("strategy_primary.py"); b = load_dev(); w = m.make_weights(b)
wh = w.iloc[11::12]   # 5m rows at xx:55 -> hour close
wh.index = wh.index.floor("h")
wh = wh.reindex(lab.C1.index).ffill()
net,turn = lab.sim(wh*0.6, fee=0.0)
print('sim nofee', {y: round(float((1+net.loc[str(y)]).prod()-1),3) for y in range(2020,2024)})
r = backtest(w,b,fee=0.0,scale=0.6,rebalance="1D",funding=False); print(r.metrics()['per_year'])
r = backtest(w,b,fee=0.0,scale=0.6,rebalance=None,funding=False); print(r.metrics()['per_year'])
# compare to older sim weights
tg = lab.ts_target([168,240,336,480,720]); w2 = lab.band_hold(tg,24,0.0)
net2,_ = lab.sim(w2*0.6, fee=0.0); print('lab sim', {y: round(float((1+net2.loc[str(y)]).prod()-1),3) for y in range(2020,2024)})
print((wh-w2).abs().loc["2020":].max())
