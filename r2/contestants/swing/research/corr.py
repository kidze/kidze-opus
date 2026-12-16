import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import pandas as pd
from opus.data import load_dev
from opus.engine import backtest, align_weights
import strategy_primary as p, strategy_alt1 as a1, strategy_alt2 as a2
from opus.benchmarks import *  # noqa
bars = load_dev(); d = {}
for n, m, s in [("p", p, 0.436), ("a1", a1, 0.443), ("a2", a2, 0.372)]:
    nav = backtest(align_weights(m.make_weights(bars), bars), bars, scale=s).nav
    d[n] = nav.resample("1D").last().pct_change()
bh = bars.close["btc"].resample("1D").last().pct_change()
df = pd.DataFrame(d); df["btc"] = bh.reindex(df.index)
print(df.corr().round(2))
