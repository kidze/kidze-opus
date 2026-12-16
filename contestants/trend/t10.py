from lab import *
ENS = blend([sig_ema(5,20),sig_ema(10,40),sig_ema(20,80),sig_ema(40,160),sig_donch(20),sig_donch(40),sig_donch(80),sig_tstat(20),sig_tstat(40),sig_tstat(80),sig_ret(20),sig_ret(40),sig_ret(80),sig_ret(160)])
w5=to_w(make_w(ENS,sscale=0.5,vspan=60))
r=backtest(w5,bars,scale=2.57)
nav=r.nav.resample("1D").last()
dd=nav/nav.cummax()-1
print(dd.resample("ME").min().round(3).to_string())
print(nav.resample("QE").last().round(0).to_string())
i=dd.idxmin(); print("max dd date", i, "peak", nav[:i].idxmax())
