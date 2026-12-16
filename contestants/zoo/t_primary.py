import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import time, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
import importlib
bars = load_dev()
mod = importlib.import_module(sys.argv[1] if len(sys.argv)>1 else "strategy_primary")
t=time.time(); w = mod.make_weights(bars); print("make_weights s", round(time.time()-t,1))
reb = getattr(mod,"REBALANCE",None)
def show(m,l):
    py=" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m["per_year"].items())
    print(f"{l:10s} CAGR {m['cagr']:+.1%} DD {m['max_dd']:.1%} Cal {m['calmar']:.2f} tr/wk {m['trades_per_week']:.1f} to/yr {m['turnover_per_year']:.0f} fees {m['fees_paid']:.0f} fund {m['funding_paid']:.0f} gross {m['avg_gross']:.2f}/{m['max_gross_seen']:.2f} | {py}")
for fee in (0.001,0.002):
    r = backtest(w,bars,fee=fee,rebalance=reb); show(r.metrics(),f"fee{fee}")
s = scale_for_dd(w,bars,rebalance=reb); print("scale",s)
for fee in (0.001,0.002):
    r = backtest(w,bars,fee=fee,rebalance=reb,scale=s); show(r.metrics(),f"sized{fee}")
# A/B periods at sized
for a,b in (("2020-01-01","2023-01-01"),("2023-01-01","2024-01-01")):
    r = backtest(w,bars,start=pd.Timestamp(a,tz="UTC"),end=pd.Timestamp(b,tz="UTC"),rebalance=reb,scale=s); show(r.metrics(),a[:4])
