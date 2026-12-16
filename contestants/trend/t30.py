import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
import trendlib as T, sleeves as S
bars=load_dev()
E=pd.Timestamp("2023-01-01",tz="UTC"); F=pd.Timestamp("2024-01-01",tz="UTC")
D,C,HI,LO=S.daily(bars)
def navd(w,scale,end=F):
    r=backtest(w,bars,end=end,scale=scale); n=r.nav.resample("1D").last().dropna(); return n.pct_change().dropna()
def rep(name,wd):
    w=D.to_5m(wd.fillna(0.0)).fillna(0.0)
    s=scale_for_dd(w,bars,end=E)
    m=backtest(w,bars,end=E,scale=s).metrics()
    py=" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m['per_year'].items())
    m3=backtest(w,bars,start=E,end=F,scale=s).metrics()
    print(f"{name:26s} scale {s:.2f} CAGR {m['cagr']:+.1%} Cal {m['calmar']:.2f} Sh {m['sharpe']:.2f} | {py} | 2023 {m3['total_return']:+.0%}",flush=True)
    return w,s
if __name__=="__main__":
    wp=T.phase_weights(bars,"B",sscale=0.5,phases=(0,)); 
    s=scale_for_dd(wp,bars,end=E); rp=navd(wp,s,E)
    print("primary ph0 scale",s, backtest(wp,bars,end=E,scale=s).metrics()['calmar'])
    for L in (10,20,40,80):
        w,s=rep(f"xs_mom L{L} top2",S.xs_mom(C,L)); r=navd(w,s,E); print("   corr w/ primary", round(float(np.corrcoef(rp.reindex(r.index).fillna(0),r)[0,1]),2))
    for L in (1,3,5,10):
        w,s=rep(f"xs_rev L{L} top2",S.xs_rev(C,L)); r=navd(w,s,E); print("   corr w/ primary", round(float(np.corrcoef(rp.reindex(r.index).fillna(0),r)[0,1]),2))
    w,s=rep("rel_trend",S.rel_trend(C,HI,LO)); r=navd(w,s,E); print("   corr w/ primary", round(float(np.corrcoef(rp.reindex(r.index).fillna(0),r)[0,1]),2))
