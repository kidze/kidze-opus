import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd, importlib.util, warnings; warnings.filterwarnings("ignore")
from opus.data import load_dev
from opus.engine import backtest
bars=load_dev()
def load(p):
    sp=importlib.util.spec_from_file_location("m"+str(abs(hash(p))),p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
T0=pd.Timestamp("2020-01-01",tz="UTC"); T1=pd.Timestamp("2024-01-01",tz="UTC")
def stats(w,s,e,fee=0.001):
    r=backtest(w,bars,start=s,end=e,fee=fee); return r,r.metrics()
for p in sys.argv[1:]:
    w=load(p).make_weights(bars)
    for lab,(s,e) in (("2020-22",(T0,pd.Timestamp("2023-01-01",tz="UTC"))),("2020-23",(T0,T1))):
        r,m=stats(w,s,e); m2=stats(w,s,e,0.002)[1]
        wm=w.copy(); wm[(wm.index>=pd.Timestamp("2021-01-25",tz="UTC"))&(wm.index<pd.Timestamp("2021-02-15",tz="UTC"))]=0.0
        mx=stats(wm,s,e)[1]
        d=r.nav.resample("1D").last().pct_change().dropna(); lr=np.log1p(d); top=lr.nlargest(10).sum()/lr.sum()
        # per-year calmar-ish: yearly return / yearly dd
        nav=r.nav; yrs={}
        for y in range(s.year,e.year if e.month==1 and e.day==1 else e.year+1):
            n=nav[str(y)]; yrs[y]=(round((n.iloc[-1]/n.iloc[0]-1)*100),round(((n/n.cummax()-1).min())*100))
        print(f"{p[-22:]:22s} {lab} Cal {m['calmar']:.2f} 2x {m2['calmar']:.2f} exSqz {mx['calmar']:.2f} top10 {top:.2f} (ret%,dd%)/yr {yrs}")
