from lab import *
from opus.sizing import scale_for_dd
ENS = blend([sig_ema(5,20),sig_ema(10,40),sig_ema(20,80),sig_ema(40,160),sig_donch(20),sig_donch(40),sig_donch(80),sig_tstat(20),sig_tstat(40),sig_tstat(80),sig_ret(20),sig_ret(40),sig_ret(80),sig_ret(160)])
for ss in (1.0,0.5,0.0):
    w5=to_w(make_w(ENS,sscale=ss,vspan=60))
    s=scale_for_dd(w5,bars,end=pd.Timestamp("2024-01-01",tz="UTC"))
    m=backtest(w5,bars,scale=s).metrics()
    print("ss",ss,"scale %.2f"%s,row(m), "maxgross %.2f"%m['max_gross_seen'])
    m=backtest(w5,bars,scale=s,end=pd.Timestamp("2023-01-01",tz="UTC")).metrics(); print("   2020-22 only:",row(m))
