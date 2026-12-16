import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
from evalfull import *
m = load("strategy_primary.py"); b = load_dev(); w = m.make_weights(b)
for fund in [True, False]:
    for fee in [0.001, 0.0]:
        r = backtest(w,b,fee=fee,scale=0.6,rebalance="1D",funding=fund); mt=r.metrics()
        print('fund',fund,'fee',fee, f'cagr {mt["cagr"]:.3f} dd {mt["max_dd"]:.3f} calmar {mt["calmar"]:.2f} sh {mt["sharpe"]:.2f}', {k:round(v,2) for k,v in mt['per_year'].items()})
r = backtest(w,b,fee=0.001,scale=0.6,rebalance="1D"); fp=r.funding_paid
print((fp.groupby(fp.index.year).sum()).round(0))
