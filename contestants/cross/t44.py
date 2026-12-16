import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
from evalfull import *
m = load("strategy_primary.py"); b = load_dev(); w = m.make_weights(b)
for fee,fund in [(0.001,True),(0.0,True),(0.0,False),(0.001,False)]:
    r = backtest(w,b,fee=fee,scale=0.622,rebalance="1D",funding=fund); mt=r.metrics()
    print('fee',fee,'fund',fund,{k:round(v,3) for k,v in mt['per_year'].items()}, 'calmar', round(mt['calmar'],2))
