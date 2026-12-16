import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
import trendlib
bars=load_dev()
E=pd.Timestamp("2023-01-01",tz="UTC")
def tr(which="B", tag="", **kw):
    w=trendlib.phase_weights(bars, which, **kw)
    s=scale_for_dd(w,bars,end=E)
    m=backtest(w,bars,end=E,scale=s).metrics(); m2=backtest(w,bars,end=E,scale=s,fee=0.002).metrics()
    py=" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m['per_year'].items())
    print(f"{tag:34s} CAGR {m['cagr']:+.1%} Cal {m['calmar']:.2f} Sh {m['sharpe']:.2f} tr/wk {m['trades_per_week']:.1f} 2xCal {m2['calmar']:.2f} | {py}", flush=True)
if __name__=="__main__":
    pass
    for ss in (0.0,0.25,0.5,0.75,1.0): tr("B",f"sscale {ss}",sscale=ss)
    for kk in (0.6,0.8,1.0,1.2,1.5): tr("B",f"kk {kk} (ks 2,3 x)",kk=kk)
    for sc in (0.5,0.7,1.0,1.4,2.0): tr("B",f"N scale {sc}",scale=sc)
    for a in (10,20,40): tr("B",f"atrn {a}",atrn=a)
    for vs in (20,40,60,90,120): tr("B",f"vspan {vs}",vspan=vs)
    tr("B","Ns 10..200 ",Ns=(10,20,40,80,160))
    tr("B","single N=40 k=2.5",Ns=(40,),ks=(2.5,))
    tr("B","phases (0,)",phases=(0,))
