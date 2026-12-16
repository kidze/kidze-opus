import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, pandas as pd, numpy as np
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
path = sys.argv[1]; spec = importlib.util.spec_from_file_location("m", path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
bars = load_dev(); w = mod.make_weights(bars); reb = mod.REBALANCE
s = scale_for_dd(w, bars, rebalance=reb); res = backtest(w, bars, scale=s, rebalance=reb)
nav = res.nav; dd = nav / nav.cummax() - 1
print("scale", s, "max gross", float(res.gross.max()), "mean gross in mkt", float(res.gross[res.gross > 0].mean()))
# worst episodes
d = dd.resample("1D").min()
ep = []; 
x = d.copy()
for _ in range(5):
    t = x.idxmin(); ep.append((str(t.date()), round(float(x.min()), 3))); x[(x.index > t - pd.Timedelta("60D")) & (x.index < t + pd.Timedelta("60D"))] = 0
print("worst DD troughs", ep)
for a, b in (("2025-10-09", "2025-10-12"), ("2020-03-10", "2020-03-14"), ("2021-05-17", "2021-05-21"), ("2024-08-03", "2024-08-07")):
    seg = nav[(nav.index >= pd.Timestamp(a, tz="UTC")) & (nav.index <= pd.Timestamp(b, tz="UTC"))]
    g = res.gross[(res.gross.index >= pd.Timestamp(a, tz="UTC")) & (res.gross.index <= pd.Timestamp(b, tz="UTC"))]
    print(a, b, "nav min/start", round(float(seg.min() / seg.iloc[0] - 1), 3), "gross max", round(float(g.max()), 2))
m = res.metrics(); print("monthly worst", m["worst_month"], "pct months up", m["pct_months_up"], "long share", m["long_share"])
