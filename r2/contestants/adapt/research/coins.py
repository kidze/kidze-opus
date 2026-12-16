import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, pandas as pd, numpy as np
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
from opus.metrics import trades_table
b=load_dev()
spec=importlib.util.spec_from_file_location("m",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
navs={}
for lab,g in [("pvt",{}),("nopvt",{"PVT_TARGET":1e9,"PVT_CAP":1.0})]:
    for k,v in g.items(): setattr(m,k,v)
    w=m.make_weights(b); s=scale_for_dd(w,b); r=backtest(w,b,scale=s)
    t=trades_table(r); t["year"]=t.entry_time.dt.year
    print(lab, "pnl by coin ($k):", (t.groupby("coin").pnl.sum()/1e3).round(0).to_dict())
    print(lab, "pnl by side:", (t.groupby("side").pnl.sum()/1e3).round(0).to_dict(), "by side+year:", (t.groupby(["year","side"]).pnl.sum()/1e3).round(0).unstack().to_dict())
    print(lab, "avg net exposure", float((w*s).sum(axis=1).loc["2020":].mean()), "avg gross", float((w*s).abs().sum(axis=1).loc["2020":].mean()))
    navs[lab]=r.nav.resample("1D").last()
d=pd.DataFrame(navs).pct_change()
btc=b.close["btc"].resample("1D").last().pct_change()
d["btc"]=btc
print(d.corr().round(2))
