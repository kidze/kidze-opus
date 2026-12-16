import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, time, json
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest, align_weights
from opus.sizing import scale_for_dd
path = sys.argv[1]
spec = importlib.util.spec_from_file_location("m", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bars = load_dev(); t=time.time()
w = align_weights(m.make_weights(bars), bars); print("secs", round(time.time()-t,1))
reb = getattr(m, "REBALANCE", None)
s = scale_for_dd(w, bars, rebalance=reb); print("scale", round(s,3))
def show(lbl, **kw):
    mm = backtest(kw.pop("ww", w), bars, scale=s, rebalance=reb, **kw).metrics()
    print(f"{lbl:10s} CAGR {mm['cagr']:+.1%} DD {mm['max_dd']:.1%} Cal {mm['calmar']:.2f} Sh {mm['sharpe']:.2f} tr/wk {mm['trades_per_week']:.1f} long {mm['long_share']:.2f} yrs " + " ".join(f"{k}:{v:+.0%}" for k,v in mm['per_year'].items()))
show("base"); nv=backtest(w,bars,scale=s,rebalance=reb).nav; ddp=nv/nv.cummax()-1; print("maxDD at", ddp.idxmin(), "peak", nv[:ddp.idxmin()].idxmax())
show("2x", fee=0.002)
show("late5", ww=w.shift(1).fillna(0))
for st in ["2022-01-01","2023-01-01","2024-01-01","2025-01-01"]:
    show("from"+st[:4], start=pd.Timestamp(st, tz="UTC"))
