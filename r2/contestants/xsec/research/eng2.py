import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, time, pandas as pd, numpy as np, itertools
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bars = load_dev()
R = pd.Timestamp("2024-01-01", tz="UTC")
for reb, stop, stl in eval(sys.argv[2]):
    m.STOP=stop; m.STOP_LONG=stl
    w = m.make_weights(bars)
    s = scale_for_dd(w, bars, rebalance=reb)
    a = backtest(w, bars, scale=s, rebalance=reb).metrics()
    b = backtest(w, bars, scale=s, rebalance=reb, start=R).metrics()
    c = backtest(w, bars, scale=s, rebalance=reb, fee=0.002).metrics()
    l = backtest(w.shift(1).fillna(0), bars, scale=s, rebalance=reb).metrics()
    print(f"reb {reb} stop {stop} stl {stl}: scale {s:.2f} CAGR {a['cagr']:+.1%} Cal {a['calmar']:.2f} rec {b['calmar']:.2f} 2x {c['calmar']:.2f} late {l['calmar']:.2f} tr/wk {a['trades_per_week']:.1f}", {k: round(v,2) for k,v in a['per_year'].items()}, flush=True)
