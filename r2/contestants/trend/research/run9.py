import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat2 import ens
from opus.metrics import trades_table
b = bars()
w = ens(b)
s = scale_for_dd(w, b, rebalance="1D", tol=3e-3)
r = backtest(w, b, scale=s, rebalance="1D")
t = trades_table(r)
t['yr'] = t.entry_time.dt.year
print("scale", s, "avg gross", r.gross.mean(), "max gross", r.gross.max())
print(t.groupby(['coin']).pnl.sum().round(0))
print(t.groupby(['side','yr']).pnl.sum().unstack().round(0))
print(t.groupby(['coin','yr']).pnl.sum().unstack().round(0))
