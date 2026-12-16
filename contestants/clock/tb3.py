from tb2 import *
def rep(label,W,s="2020-01-01",e="2023-01-01"):
    S=pd.Timestamp(s,tz="UTC"); E=pd.Timestamp(e,tz="UTC")
    w=to_w(W)
    r1=backtest(w,bars,start=S,end=E,fee=0.001); m1=r1.metrics()
    m2=backtest(w,bars,start=S,end=E,fee=0.002).metrics()
    wm=w.copy(); wm[(wm.index>=pd.Timestamp("2021-01-25",tz="UTC"))&(wm.index<pd.Timestamp("2021-02-15",tz="UTC"))]=0.0
    mx=backtest(wm,bars,start=S,end=E,fee=0.001).metrics()
    nav=r1.nav; d=nav.resample("1D").last().pct_change().dropna(); lr=np.log1p(d); top=lr.nlargest(10).sum()/lr.sum()
    py=[round(v*100) for v in m1['per_year'].values()]
    print(f"{label:22s} C {m1['cagr']*100:5.1f} DD {m1['max_dd']*100:6.1f} Cal {m1['calmar']:5.2f} | 2x Cal {m2['calmar']:5.2f} | exSqz Cal {mx['calmar']:5.2f} | top10 {top:4.2f} | yrs {py}")
if __name__=="__main__":
    rep("bin",manage(signals2(fs['bin'])))
    for cap in (1.5,2.0,2.5,3.0):
        rep(f"z cap{cap}",manage(signals2(lambda m,z,c=cap:np.minimum(z,c))))
    rep("z cap2 floor",manage(signals2(lambda m,z:np.clip(z,1.0,2.0))))
    rep("z^2 cap",manage(signals2(lambda m,z:np.minimum(z,2.0)**2)))
    rep("m*z cap",manage(signals2(lambda m,z:np.minimum(np.sqrt(m*z),2.0))))
    for cap in (1.5,2.0,2.5): rep(f"m cap{cap}",manage(signals2(lambda m,z,c=cap:np.minimum(m,c))))
