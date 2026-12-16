import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, pandas as pd, numpy as np
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bars = load_dev(); R = pd.Timestamp("2024-01-01", tz="UTC"); reb="8h"
base = dict(LOOKBACKS_H=m.LOOKBACKS_H, CARRY_H=m.CARRY_H, WC=m.WC, K=m.K, STOP=m.STOP)
for ov in eval(sys.argv[2]):
    for k,v in base.items(): setattr(m,k,v)
    for k,v in ov.items(): setattr(m,k,v)
    # scores() binds defaults at def time -> pass through wrapper
    orig = m.scores
    w = None
    d, s = orig(bars, lookbacks=m.LOOKBACKS_H, carry_h=m.CARRY_H, wc=m.WC)
    m_scores = m.scores
    m.scores = lambda b, **kw: (d, s)
    w = m.make_weights(bars); m.scores = m_scores
    sc = scale_for_dd(w, bars, rebalance=reb)
    a = backtest(w, bars, scale=sc, rebalance=reb).metrics(); b = backtest(w, bars, scale=sc, rebalance=reb, start=R).metrics()
    c = backtest(w, bars, scale=sc, rebalance=reb, fee=0.002).metrics()
    print(ov, f"CAGR {a['cagr']:+.1%} Cal {a['calmar']:.2f} rec {b['calmar']:.2f} recCAGR {b['cagr']:+.1%} 2x {c['calmar']:.2f}", {k: round(v,2) for k,v in a['per_year'].items()}, flush=True)
