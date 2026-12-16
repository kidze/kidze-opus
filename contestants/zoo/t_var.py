import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import pandas as pd, numpy as np
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
import zoocore
bars = load_dev()
def run(label, reb=None, **kw):
    w = zoocore.build_weights(bars, **kw)
    s = scale_for_dd(w,bars,rebalance=reb)
    m1 = backtest(w,bars,rebalance=reb,scale=s).metrics()
    m2 = backtest(w,bars,rebalance=reb,scale=s,fee=0.002).metrics()
    print(f"{label:28s} scale {s:.2f} CAGR {m1['cagr']:+.0%} Cal {m1['calmar']:.2f} tr/wk {m1['trades_per_week']:.1f} 2x Cal {m2['calmar']:.2f} fees {m1['fees_paid']:.0f} maxg {m1['max_gross_seen']:.2f}", {k[2:]:round(v,2) for k,v in m1['per_year'].items()}, flush=True)
run("thr.03 reb None")
run("thr.03 reb 1D", reb="1D")
run("thr.00 reb None", thr=0.0)
run("thr.015 reb None", thr=0.015)
run("thr.05 reb None", thr=0.05)
run("thr.03 k=.25", k=0.25)
run("thr.03 k=0", k=0.0)
run("top8 k=.5", members=[('ichimoku','1D'),('keltner','4h'),('keltner','1D'),('bb_brk','1D'),('sma_filter','4h'),('wavetrend','1D'),('aroon','1D'),('ichimoku','4h')])
