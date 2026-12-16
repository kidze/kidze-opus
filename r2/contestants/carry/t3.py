import warnings; warnings.filterwarnings("ignore")
from lab import *
listed = C.notna()
def xs_z(sig):
    s = sig.where(listed)
    rk = s.rank(axis=1); n = s.notna().sum(axis=1)
    return rk.sub((n+1)/2, axis=0).div(n, axis=0)
def unit(z): return z.div(z.abs().sum(axis=1),axis=0).fillna(0)
vol = R.rolling(30).std()
def mk(Lms, Lcs, wc, iv=False, hold=1):
    m = sum(xs_z(C.pct_change(L,fill_method=None)) for L in Lms)/len(Lms)
    c = sum(-xs_z(FRK.rolling(L).mean()) for L in Lcs)/len(Lcs)
    s = m + wc*c
    if iv: s = s/vol; s = s.sub(s.mean(axis=1),axis=0)
    w = unit(s)
    if hold>1:
        k = np.arange(len(w))//hold
        w = w.groupby(k).transform("first")
    return w
report(mk([30],[30],0.5), "base m30 c30 .5")
report(mk([14,30,60],[7,14,30],0.5), "ens m14/30/60 c7/14/30 .5")
report(mk([14,30,60],[7,14,30],1.0), "ens m14/30/60 c7/14/30 1")
report(mk([20,30,45],[7,14,30],0.75), "ens m20/30/45 c7/14/30 .75")
report(mk([20,30,45],[7,14,30],0.75,iv=True), "ens m20/30/45 c7/14/30 .75 iv")
report(mk([14,30,60],[7,14,30],0.75,iv=True), "ens m14/30/60 c .75 iv")
for h in (2,3,7):
    report(mk([20,30,45],[7,14,30],0.75,hold=h), f"ens .75 hold{h}")
report(mk([20,30,45],[],0.0), "mom only ens")
report(mk([20,30,45],[7,14,30],0.75), "ens .75 lag2",lag=2)
# carry only ensemble
c = sum(-xs_z(FRK.rolling(L).mean()) for L in (7,14,30))/3
report(unit(c), "carry only ens")
# correlation of mom and carry sigs
m = sum(xs_z(C.pct_change(L,fill_method=None)) for L in (20,30,45))/3
print("corr mom vs carry signal", np.corrcoef(m.stack().values, c.reindex_like(m).stack().reindex(m.stack().index).fillna(0).values)[0,1])
