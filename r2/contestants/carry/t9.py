import warnings; warnings.filterwarnings("ignore")
from lab import *
listed = C.notna()
def xs_z(sig):
    s = sig.where(listed); rk = s.rank(axis=1); n = s.notna().sum(axis=1)
    return rk.sub((n+1)/2, axis=0).div(n, axis=0)
def unit(z): return z.div(z.abs().sum(axis=1),axis=0).fillna(0)
F = FR.where(listed)
m = sum(xs_z(C.pct_change(L,fill_method=None)) for L in (20,30,45))/3
c = sum(-xs_z(F.rolling(L).mean()) for L in (7,14,30))/3
report(unit((m+0.75*c).ewm(span=3,min_periods=1).mean()), "XS primary")
def cval(scale, clip):
    out=0
    for L in (7,14,30):
        f=F.rolling(L).mean(); dv=-(f.sub(f.mean(axis=1),axis=0))/scale
        out = out + dv.clip(-clip,clip)
    return out/3
for scale in (0.00005,0.0001,0.0002,0.0004):
    for clip in (0.5,1.0):
        cv=cval(scale,clip)
        report(unit((m+cv).ewm(span=3,min_periods=1).mean()), f"mom + carry val sc{scale} clip{clip}")
# disp
disp = F.rolling(14).mean().std(axis=1)
print((disp.groupby(disp.index.year).mean()*1e4).round(3))
