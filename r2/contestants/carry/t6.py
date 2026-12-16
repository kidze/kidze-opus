import warnings; warnings.filterwarnings("ignore")
from lab import *
listed = C.notna()
def xs_z(sig):
    s = sig.where(listed); rk = s.rank(axis=1); n = s.notna().sum(axis=1)
    return rk.sub((n+1)/2, axis=0).div(n, axis=0)
def unit(z): return z.div(z.abs().sum(axis=1),axis=0).fillna(0)
F = FR
m = sum(xs_z(C.pct_change(L,fill_method=None)) for L in (20,30,45))/3
c = sum(-xs_z(F.rolling(L).mean()) for L in (7,14,30))/3
rx = report(unit((m+0.75*c).ewm(span=3,min_periods=1).mean()), "XS primary")
vol = R.rolling(30).std()
mra = sum(xs_z(C.pct_change(L,fill_method=None)/vol) for L in (20,30,45))/3
report(unit((mra+0.75*c).ewm(span=3,min_periods=1).mean()), "XS riskadj mom + carry")
# funding change XS
for L in (7,14):
    dch = F.rolling(L).mean() - F.rolling(4*L).mean()
    r=report(unit(xs_z(dch).ewm(span=3,min_periods=1).mean()), f"XS long rising funding L{L}")
    r=report(unit(-xs_z(dch).ewm(span=3,min_periods=1).mean()), f"XS long falling funding L{L}")
    report(unit((m+0.75*c+0.5*xs_z(dch)).ewm(span=3,min_periods=1).mean()), f"primary + rising funding L{L}")
    report(unit((m+0.75*c-0.5*xs_z(dch)).ewm(span=3,min_periods=1).mean()), f"primary + falling funding L{L}")
# funding level vs own history (crowding vs self)
f14=F.rolling(14).mean(); own=(f14-f14.rolling(180,min_periods=60).median())
report(unit((m+0.75*c-0.5*xs_z(own)).ewm(span=3,min_periods=1).mean()), "primary - own-hist funding")
# top/bottom 2 discretization
s=(m+0.75*c).ewm(span=3,min_periods=1).mean()
rk=s.rank(axis=1); n=s.notna().sum(axis=1)
tb=(rk.le(2).astype(float)*-1 + rk.ge(n.values[:,None]-1).astype(float)).where(listed)
report(unit(tb), "primary top2/bot2")
# 30d volume-weighted? skip. Correlation:
print("corr carry-only vs mom-only daily",
  sim(unit(c)).corr(sim(unit(m))))
# beta of primary to basket
bk = sim(pd.DataFrame(1/6, index=C.index, columns=C.columns).where(listed).fillna(0))
print("corr primary vs basket", rx.corr(bk))
