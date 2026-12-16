import warnings; warnings.filterwarnings("ignore")
from lab import *
listed = C.notna()
def xs_z(sig):
    s = sig.where(listed)
    rk = s.rank(axis=1); n = s.notna().sum(axis=1)
    return rk.sub((n+1)/2, axis=0).div(n, axis=0)
def unit(z): return z.div(z.abs().sum(axis=1),axis=0).fillna(0)
def score(Lms, Lcs, wc):
    m = sum(xs_z(C.pct_change(L,fill_method=None)) for L in Lms)/len(Lms)
    c = sum(-xs_z(FRK.rolling(L).mean()) for L in Lcs)/len(Lcs) if Lcs else 0*m
    return m + wc*c
def mk(Lms,Lcs,wc,ema=1,rnd=None):
    s = score(Lms,Lcs,wc)
    if ema>1: s = s.ewm(span=ema, min_periods=1).mean()
    w = unit(s)
    if rnd: w = (w/rnd).round()*rnd
    return w
report(mk([20,30,45],[],0), "mom only ens")
report(unit(score([20,30,45],[7,14,30],1e9)/1e9), "carry only ens")
for wc in (0.5,0.75,1.0,1.5):
  for ema in (1,3,5,8):
    report(mk([20,30,45],[7,14,30],wc,ema=ema), f"ens wc{wc} ema{ema}")
report(mk([20,30,45],[7,14,30],0.75,ema=5,rnd=0.05), "ens .75 ema5 rnd.05")
report(mk([20,30,45],[7,14,30],0.75,ema=5,rnd=0.05), "ens .75 ema5 rnd.05 lag2", lag=2)
report(mk([10,20,30],[3,7,14],0.75,ema=5), "short ens .75 ema5")
report(mk([30,45,60],[14,30,60],0.75,ema=5), "long ens .75 ema5")
