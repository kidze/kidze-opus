from lab import *
ENS = blend([sig_ema(5,20),sig_ema(10,40),sig_ema(20,80),sig_ema(40,160),sig_donch(20),sig_donch(40),sig_donch(80),sig_tstat(20),sig_tstat(40),sig_tstat(80),sig_ret(20),sig_ret(40),sig_ret(80),sig_ret(160)])
W = make_w(ENS, sscale=0.5)
# per coin contribution: pnl by coin per year
wl=W.shift(1).fillna(0)
pc = wl*(RET-FD) - 0.001*W.diff().abs().shift(1).fillna(0)
pc = pc.loc["2020-01-01":"2023-01-01"]
tot = pc.sum(axis=1)
print("per coin ann pnl (sum of weight*ret, unscaled) by year")
print(pc.groupby(pc.index.year).sum().round(3))
print("long vs short")
for nm,m in (("long",W>0),("short",W<0)):
    x = ((wl.where(m.shift(1).fillna(False),0))*(RET-FD)).loc["2020-01-01":"2023-01-01"]
    print(nm, x.groupby(x.index.year).sum().sum(axis=1).round(3).to_dict())
# portfolio vol targeting
base = (wl*(RET-FD)).sum(axis=1)
for span in (20,60):
    pv = base.ewm(span=span).std()*np.sqrt(365)
    for tgt in (0.1,):
        scale=(tgt/pv).clip(upper=3).shift(1).fillna(1)  # scaling known at day close
        W2 = W.mul(scale.shift(-1).fillna(1),axis=0) if False else W.mul((tgt/pv).clip(upper=3).fillna(1),axis=0)
        print("portvol span",span,frow(fast(W2,dd_target=0.2)))
print("base", frow(fast(W,dd_target=0.2)))
