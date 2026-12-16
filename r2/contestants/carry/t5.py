import warnings; warnings.filterwarnings("ignore")
from lab import *
listed = C.notna()
def xs_z(sig):
    s = sig.where(listed); rk = s.rank(axis=1); n = s.notna().sum(axis=1)
    return rk.sub((n+1)/2, axis=0).div(n, axis=0)
def unit(z): return z.div(z.abs().sum(axis=1),axis=0).fillna(0)
FRm = FR  # daily mean funding
m = sum(xs_z(C.pct_change(L,fill_method=None)) for L in (20,30,45))/3
c = sum(-xs_z(FRm.rolling(L).mean()) for L in (7,14,30))/3
xs = unit((m+0.75*c).ewm(span=3,min_periods=1).mean())
rx = report(xs, "XS primary")
# basket TS signals
bret = R.mean(axis=1)
avgf = FRm.where(listed).mean(axis=1)
def ts_all(sig):  # same sign for all listed coins, equal weight 1/6
    return pd.DataFrame({k: sig for k in C.columns}).where(listed).fillna(0)/6
for L in (30,50,100):
    tr = np.sign(C/C.rolling(L).mean()-1).fillna(0)/6
    r = report(tr, f"TS trend{L}")
    print("   corr w XS", round(r.corr(rx),2))
    for thr in (0.0002,0.0003,0.0005):
        f7 = FRm.rolling(3).mean()
        tr2 = tr.where(~((tr>0)&(f7>thr)),0).where(~((tr<0)&(f7<-thr/2)),0)
        report(tr2, f"  TS trend{L} no-crowd thr{thr}")
# aggregate funding regime
for L in (7,14,30):
    af = avgf.rolling(L).mean()
    z = (af-af.rolling(365,min_periods=90).mean())/af.rolling(365,min_periods=90).std()
    report(ts_all(-np.sign(z).where(z.abs()>1,0)), f"basket fade agg funding z L{L}")
    report(ts_all(np.sign(z).where(z.abs()>0.5,0)), f"basket follow agg funding z L{L}")
# coinbase premium btc
cbp = (EXT['cb_btc']/C['btc']-1)
for L in (1,3,7):
    p = cbp.rolling(L).mean()
    pz = (p - p.rolling(90,min_periods=30).mean())/p.rolling(90,min_periods=30).std()
    report(ts_all(np.sign(pz).where(pz.abs()>0.5,0)), f"basket follow CB premium z L{L}")
