import warnings; warnings.filterwarnings("ignore")
from lab import *
listed = C.notna()
def xs_z(sig):
    s = sig.where(listed)
    rk = s.rank(axis=1); n = s.notna().sum(axis=1)
    return rk.sub((n+1)/2, axis=0).div(n, axis=0)
def unit(z): return z.div(z.abs().sum(axis=1),axis=0).fillna(0)
mom = {L: xs_z(C.pct_change(L,fill_method=None)) for L in (14,20,30,45,60,90)}
car = {L: -xs_z(FRK.rolling(L).mean()) for L in (3,7,14,30)}
for Lm in (14,30,60,90):
    report(unit(mom[Lm]), f"mom{Lm}")
    for Lc in (7,14,30):
        for wc in (0.5,1.0):
            report(unit(mom[Lm]+wc*car[Lc]), f"mom{Lm}+{wc}car{Lc}")
# vol-adjusted momentum residual vs funding: funding relative to own history (z)
for Lc in (7,14):
    f=FRK.rolling(Lc).mean(); fz=(f-f.rolling(180,min_periods=60).mean())/f.rolling(180,min_periods=60).std()
    report(unit(-xs_z(fz)), f"XS short high funding-z L{Lc}")
    report(unit(mom[30]-xs_z(fz)), f"mom30 - fz L{Lc}")
