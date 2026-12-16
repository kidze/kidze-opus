import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
import strategy_primary as sp, strategy_alt1 as a1, strategy_alt2 as a2
bars=load_dev()
for mod,s in ((sp,0.736),(a1,0.737),(a2,0.457)):
    w=mod.make_weights(bars); r=backtest(w,bars,scale=s); nav=r.nav.resample("1D").last().dropna()
    out=[]
    for st in pd.date_range("2020-01-01","2023-01-01",freq="MS",tz="UTC"):
        seg=nav[st:st+pd.Timedelta(days=365)]
        if len(seg)<360: continue
        ret=seg.iloc[-1]/seg.iloc[0]-1; dd=(seg/seg.cummax()-1).min(); out.append((ret,dd))
    o=np.array(out)
    print(mod.NAME,"rolling 12m: n",len(o),"ret min %.0f%% med %.0f%% max %.0f%%; share>0 %.0f%%; worst DD %.0f%%; median Calmar %.2f"%(o[:,0].min()*100,np.median(o[:,0])*100,o[:,0].max()*100,(o[:,0]>0).mean()*100,o[:,1].min()*100,np.median(o[:,0]/abs(o[:,1]))))
    print("  gross avg %.2f max %.2f"%(r.gross.mean(),r.gross.max()))
