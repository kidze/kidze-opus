from lab import *
ENS = blend([sig_ema(5,20),sig_ema(10,40),sig_ema(20,80),sig_ema(40,160),sig_donch(20),sig_donch(40),sig_donch(80),sig_tstat(20),sig_tstat(40),sig_tstat(80),sig_ret(20),sig_ret(40),sig_ret(80),sig_ret(160)])
W = make_w(ENS, sscale=0.5, vspan=60)
wl=W.shift(1).fillna(0)
p=((wl*(RET-FD)).sum(axis=1) - 0.001*W.diff().abs().sum(axis=1).shift(1).fillna(0)).loc["2020-01-01":"2024-01-01"]
nav=(1+p*8).cumprod()
dd=nav/nav.cummax()-1
print(dd.resample("QE").min().round(3))
print("worst days", p.nsmallest(8).round(4))
p0=((wl*RET).sum(axis=1)).loc["2020-01-01":"2024-01-01"]; pf=((wl*FD).sum(axis=1)).loc["2020-01-01":"2024-01-01"]
print("funding cost per year (unscaled)", pf.groupby(pf.index.year).sum().round(4).to_dict())
print("gross price pnl", p0.groupby(p0.index.year).sum().round(3).to_dict())
print("avg gross", W.abs().sum(axis=1).loc["2020":"2023"].mean(), W.abs().sum(axis=1).max())
