import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, pandas as pd, numpy as np, json
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
b=load_dev()
path=sys.argv[1]; grid=json.loads(sys.argv[2])
spec=importlib.util.spec_from_file_location("m",path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for g in grid:
    for k,v in g.items(): setattr(m,k,tuple(v) if isinstance(v,list) else v)
    w=m.make_weights(b); s=scale_for_dd(w,b,rebalance=m.REBALANCE)
    a=backtest(w,b,scale=s).metrics(); a2=backtest(w,b,scale=s,fee=0.002).metrics(); r=backtest(w,b,scale=s,start=pd.Timestamp("2024-01-01",tz="UTC")).metrics()
    print(g, f"Cal {a['calmar']:.2f} 2x {a2['calmar']:.2f} rec {r['calmar']:.2f} CAGR {a['cagr']:+.0%} | "+" ".join(f"{v:+.0%}" for v in a['per_year'].values()), flush=True)
