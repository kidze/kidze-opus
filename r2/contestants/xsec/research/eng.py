import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, time, pandas as pd, numpy as np
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
path = sys.argv[1]; reb = sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!="None" else None
spec = importlib.util.spec_from_file_location("m", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bars = load_dev(); t=time.time(); w = m.make_weights(bars); print("secs", time.time()-t)
s = scale_for_dd(w, bars, rebalance=reb); print("scale", s)
def show(lab, **kw):
    r = backtest(w if "wx" not in kw else kw.pop("wx"), bars, scale=s, rebalance=reb, **kw).metrics()
    print(f"{lab:10s} CAGR {r['cagr']:+.1%} DD {r['max_dd']:.1%} Cal {r['calmar']:.2f} Sh {r['sharpe']:.2f} tr/wk {r['trades_per_week']:.1f} fees {r['fees_paid']:.0f} fund {r['funding_paid']:.0f}", {k: round(v,2) for k,v in r['per_year'].items()})
show("base"); show("2x", fee=0.002); show("late", wx=w.shift(1).fillna(0))
for st in ["2022-01-01","2023-01-01","2024-01-01","2025-01-01"]: show("from"+st[:4], start=pd.Timestamp(st, tz="UTC"))
r = backtest(w, bars, scale=s, rebalance=reb); nav=r.nav; dd = nav/nav.cummax()-1
print("worst dd at", dd.idxmin(), "peak", nav[:dd.idxmin()].idxmax())
