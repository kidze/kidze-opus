from lab import *
listed = C.notna()
def xs_rank(sig):
    s = sig.where(listed)
    rk = s.rank(axis=1)
    n = s.notna().sum(1)
    z = rk.sub((n+1)/2, axis=0).div(n, axis=0)   # -0.5..0.5
    return z.div(z.abs().sum(1),axis=0).fillna(0)  # unit gross, neutral
# baseline trend
for L in (20,50,100):
    tr = np.sign(C/C.rolling(L).mean()-1).fillna(0)/6
    report(tr, f"TS trend {L}")
# XS carry: short high funding
for L in (1,3,7,14,30):
    f = FRK.rolling(L).mean()
    report(-xs_rank(f), f"XS carry short-high fund L{L}")
    report(xs_rank(f), f"XS carry LONG-high fund L{L}")
# TS funding contrarian vs follow
for L in (3,7,14):
    f = FRK.rolling(L).mean()
    dev = f - 0.0001
    report(-np.sign(dev).where(dev.abs()>0.00002,0).fillna(0)/6, f"TS fade funding dev L{L}")
    z = (f - f.rolling(90).mean())/f.rolling(90).std()
    report((-np.sign(z).where(z.abs()>1,0)).fillna(0)/6, f"TS fade funding z>1 L{L}")
# XS momentum for reference
for L in (7,30):
    report(xs_rank(C.pct_change(L,fill_method=None)), f"XS mom {L}")
