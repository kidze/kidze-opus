import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import time, numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
import trendlib
bars=load_dev()
def run(which, tag="", **kw):
    t=time.time(); w=trendlib.phase_weights(bars, which, **kw); dt=time.time()-t
    s=scale_for_dd(w,bars)
    out=[]
    for fee in (0.001,0.002):
        m=backtest(w,bars,scale=s,fee=fee).metrics(); out.append(m)
    m=out[0]
    py=" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m['per_year'].items())
    print(f"{which}{tag}: {dt:.0f}s scale {s:.2f} 1x CAGR {m['cagr']:+.1%} DD {m['max_dd']:.1%} Cal {m['calmar']:.2f} Sh {m['sharpe']:.2f} tr/wk {m['trades_per_week']:.1f} | 2x Cal {out[1]['calmar']:.2f} | {py}", flush=True)
    return w,s
if __name__=="__main__":
    for which in ("A","B","AB"): run(which)
