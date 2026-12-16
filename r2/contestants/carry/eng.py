import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import warnings; warnings.filterwarnings("ignore")
import importlib, time; import pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
b = load_dev()
mod = importlib.import_module(sys.argv[1])
def run(label, **kw):
    t=time.time(); w = mod.make_weights(b, **kw); t1=time.time()-t
    s = scale_for_dd(w, b, rebalance=mod.REBALANCE)
    m = backtest(w, b, scale=s, rebalance=mod.REBALANCE).metrics()
    m2 = backtest(w, b, scale=s, fee=0.002, rebalance=mod.REBALANCE).metrics()
    ml = backtest(w.shift(1).fillna(0), b, scale=s, rebalance=mod.REBALANCE).metrics()
    mr = backtest(w, b, scale=s, rebalance=mod.REBALANCE, start=pd.Timestamp("2024-01-01",tz="UTC")).metrics()
    m5 = backtest(w, b, scale=s, rebalance=mod.REBALANCE, start=pd.Timestamp("2025-01-01",tz="UTC")).metrics()
    print(f"{label:34s} t{t1:.0f}s sc {s:.2f} CAGR {m['cagr']:+.0%} DD {m['max_dd']:.0%} Cal {m['calmar']:.2f} | 2x {m2['calmar']:.2f} late {ml['calmar']:.2f} | 24+ {mr['calmar']:.2f} 25+ {m5['calmar']:.2f} | tr/wk {m['trades_per_week']:.1f} | "+" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m['per_year'].items()), flush=True)
run("default")
for kw in eval(sys.argv[2]) if len(sys.argv)>2 else []:
    run(str(kw), **kw)
