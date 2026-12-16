import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *
import trend_core as tc
from opus.metrics import trades_table
b = bars()
w = tc.trend_weights(b, 0.5, 0.00005)
s = 1.463
r = backtest(w, b, scale=s, rebalance="1D"); t = trades_table(r); t['yr'] = t.entry_time.dt.year
print(t.groupby(['side','yr']).pnl.sum().unstack().round(0))
print(t.groupby(['coin','yr']).pnl.sum().unstack().round(0))
print("avg gross", r.gross.mean(), "max", r.gross.max(), "long share", (t.side=="long").mean())
for c in w.columns:
    w2 = w.copy(); w2[c] = 0.0
    print("drop", c, fmt(ev(w2, reb="1D", full=False)), flush=True)
wa = tc.trend_weights(b, 1.0, 0.00005)
n1 = backtest(w, b, rebalance="1D").nav.resample("1D").last().pct_change()
n2 = backtest(wa, b, rebalance="1D").nav.resample("1D").last().pct_change()
nb = b.close["btc"].resample("1D").last().pct_change().reindex(n1.index)
print("corr prim/alt1", n1.corr(n2), "prim/btc", n1.corr(nb), "alt1/btc", n2.corr(nb))
