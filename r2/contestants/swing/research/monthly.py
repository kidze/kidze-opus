import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest, align_weights
import strategy_primary as p, strategy_alt1 as a
bars = load_dev()
wp = align_weights(p.make_weights(bars), bars); wa = align_weights(a.make_weights(bars), bars)
np_ = backtest(wp, bars, scale=0.436).nav; na = backtest(wa, bars, scale=0.5).nav
dp = np_.resample("1D").last().pct_change(); da = na.resample("1D").last().pct_change()
print("daily corr primary vs alt1", round(dp.corr(da),2))
m = np_.resample("ME").last().pct_change()
print((m[m.index>="2024-06-01"]*100).round(1).to_string())
