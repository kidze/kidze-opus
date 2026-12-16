import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, pandas as pd, numpy as np, json
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
b=load_dev()
path=sys.argv[1]; grid=json.loads(sys.argv[2])
spec=importlib.util.spec_from_file_location("m",path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for g in grid:
    for k,v in g.items(): setattr(m,k,tuple(tuple(x) for x in v) if isinstance(v,list) else v)
    w=m.make_weights(b); s=scale_for_dd(w,b,rebalance=m.REBALANCE)
    nav=backtest(w,b,scale=s).nav
    d=nav.resample("1D").last()
    out=[]
    for st in pd.date_range("2020-01-01","2024-12-01",freq="MS",tz="UTC"):
        x=d.loc[st:st+pd.Timedelta(days=365)]
        r=x.iloc[-1]/x.iloc[0]-1; dd=(x/x.cummax()-1).min()
        out.append((r,dd,r/abs(dd)))
    o=pd.DataFrame(out,columns=["ret","dd","cal"])
    o24=o.iloc[-24:]
    print(g, f"1y windows: ret med {o.ret.median():+.0%} p10 {o.ret.quantile(.1):+.0%} | dd med {o.dd.median():.0%} worst {o.dd.min():.0%} | cal med {o.cal.median():.2f} p10 {o.cal.quantile(.1):.2f} | since2023 cal med {o24.cal.median():.2f} p10 {o24.cal.quantile(.1):.2f} | frac ret>0 {(o.ret>0).mean():.0%}",flush=True)
