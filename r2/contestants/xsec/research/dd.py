import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, pandas as pd, numpy as np
from opus.data import load_dev
from opus.engine import backtest
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bars = load_dev(); w = m.make_weights(bars)
r = backtest(w, bars, scale=0.45, rebalance="8h")
nav = r.nav; dd = nav/nav.cummax()-1
# episodes: top 5 drawdowns
d = dd.resample("1D").min()
print(d.nsmallest(15))
a,b = pd.Timestamp("2021-01-27",tz="UTC"), pd.Timestamp("2021-02-01",tz="UTC")
pos = r.positions[a:b]; cl = bars.close[a:b]
pnl = (pos.shift() * cl.diff()).sum()
print("pnl by coin in window", pnl.round(0).to_dict())
print(w[a:b].resample("8h").last().round(3))
