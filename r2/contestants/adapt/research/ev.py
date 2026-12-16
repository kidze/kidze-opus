import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import time, importlib.util, pandas as pd, numpy as np
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
b=load_dev()
for path in sys.argv[1:]:
    spec=importlib.util.spec_from_file_location("m",path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    t=time.time(); w=m.make_weights(b); dt=time.time()-t
    s=scale_for_dd(w,b,rebalance=m.REBALANCE)
    def row(**kw):
        x=backtest(w,b,scale=s,rebalance=m.REBALANCE,**kw).metrics(); return x
    a=row(); a2=row(fee=0.002); r24=row(start=pd.Timestamp("2024-01-01",tz="UTC")); r25=row(start=pd.Timestamp("2025-01-01",tz="UTC"))
    print(f"{path.split(chr(92))[-1]} t={dt:.1f}s scale={s:.2f} CAGR {a['cagr']:+.1%} DD {a['max_dd']:.1%} Cal {a['calmar']:.2f} | 2x Cal {a2['calmar']:.2f} | 24->H Cal {r24['calmar']:.2f} CAGR {r24['cagr']:+.1%} | 25->H Cal {r25['calmar']:.2f} | tpw {a['trades_per_week']:.1f} | yrs "+" ".join(f"{k}:{v:+.0%}" for k,v in a['per_year'].items()))
