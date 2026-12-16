import warnings; warnings.filterwarnings("ignore")
from lab import *
listed = C.notna()
V = D.volume*C
def xs_z(sig):
    s = sig.where(listed); rk = s.rank(axis=1); n = s.notna().sum(axis=1)
    return rk.sub((n+1)/2, axis=0).div(n, axis=0)
def unit(z): return z.div(z.abs().sum(axis=1),axis=0).fillna(0)
F = FR.where(listed)
m = sum(xs_z(C.pct_change(L,fill_method=None)) for L in (20,30,45))/3
c = sum(-xs_z(F.rolling(L).mean()) for L in (7,14,30))/3
base = m+0.75*c
prim = report(unit(base.ewm(span=3,min_periods=1).mean()), "XS primary")
facs = {
 "volsurge7/60": xs_z(V.rolling(7).mean()/V.rolling(60).mean()),
 "lowvol30": -xs_z(R.rolling(30).std()),
 "fundvol30": -xs_z(F.rolling(30).std()),
 "maxret(lottery)": -xs_z(R.rolling(30).max()),
 "skew60": -xs_z(R.rolling(60).skew()),
 "52w-high prox": xs_z(C/C.rolling(180,min_periods=60).max()),
}
for k,f in facs.items():
    r = report(unit(f.ewm(span=3,min_periods=1).mean()), f"alone {k}")
    report(unit((base+0.5*f).ewm(span=3,min_periods=1).mean()), f"prim + .5 {k}")
    report(unit((base-0.5*f).ewm(span=3,min_periods=1).mean()), f"prim - .5 {k}")
