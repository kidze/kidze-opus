import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import os, pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\xsec")
from opus.data import load_dev
from opus.engine import backtest
import strategy_primary as P
bars = load_dev()
W = {"primary": P.build(bars), "alt1": P.build(bars, tilt=0.3), "alt2": P.build(bars, k=3)}
S = {"primary":0.497,"alt1":0.449,"alt2":0.647}
dr = {}
for k,w in W.items():
    r = backtest(w, bars, scale=S[k], rebalance="8h")
    dr[k] = r.nav.resample("1D").last().pct_change()
    if k=="primary":
        cl = bars.close.reindex(r.positions.index)
        pnl = (r.positions.shift() * cl.diff()).fillna(0) - r.funding_paid.fillna(0)
        print("price+funding pnl by coin per year ($):"); print(pnl.groupby(pnl.index.year).sum().round(0))
        g = r.positions.mul(cl).div(r.nav.iloc[1:].values, axis=0)
        print("net exposure mean/std:", g.sum(1).mean().round(3), g.sum(1).std().round(3))
        btc = bars.close["btc"].resample("1D").last().pct_change()
        print("corr daily with BTC:", round(dr[k].corr(btc),3), " beta:", round(dr[k].cov(btc)/btc.var(),3))
print(pd.DataFrame(dr).corr().round(2))
# components (gross-1 books, unscaled), engine
d, s0 = P.scores(bars)
_, sm = P.scores(bars, wc=0.0)
for lab, sc in [("mom only", sm)]:
    w = P.squeeze_guard(bars, P.tranche_book(d, P._rank_ls(sc, 2)))
    m = backtest(w, bars, scale=0.5, rebalance="8h").metrics()
    print(lab, f"cagr {m['cagr']:+.1%} dd {m['max_dd']:.1%} cal {m['calmar']:.2f}", {k: round(v,2) for k,v in m['per_year'].items()})
fund = d.funding_rate.where(d.close.notna()); car = -fund.rolling(168, min_periods=84).mean()
car = car.where(sm.notna())
w = P.squeeze_guard(bars, P.tranche_book(d, P._rank_ls(car, 2)))
m = backtest(w, bars, scale=0.5, rebalance="8h").metrics()
print("carry only", f"cagr {m['cagr']:+.1%} dd {m['max_dd']:.1%} cal {m['calmar']:.2f}", {k: round(v,2) for k,v in m['per_year'].items()})
