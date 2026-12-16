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
prim = unit((m+0.75*c).ewm(span=3,min_periods=1).mean())
r = sim(prim); nav=(1+r).cumprod(); dd=nav/nav.cummax()-1
print("worst dd", dd.min(), dd.idxmin(), "peak", nav[:dd.idxmin()].idxmax())
print(dd.resample("YE").min())
def stats_scaled(r, label):
    # scale to 20% dd then report cagr, recent
    lo,hi=0.01,5
    for _ in range(40):
        k=(lo+hi)/2; n=(1+k*r).cumprod(); d=(n/n.cummax()-1).min()
        if d<-0.2: hi=k
        else: lo=k
    rr=k*r; n=(1+rr).cumprod(); yrs=len(rr)/365.25
    rec=rr[rr.index>="2024-01-01"]; nr=(1+rec).cumprod(); 
    rc=(nr.iloc[-1]**(365.25/len(rec))-1); rdd=(nr/nr.cummax()-1).min()
    r25=rr[rr.index>="2025-01-01"]; n5=(1+r25).cumprod()
    print(f"{label:36s} k {k:.2f} CAGR {n.iloc[-1]**(1/yrs)-1:+.1%} | 24+ CAGR {rc:+.1%} DD {rdd:.1%} Cal {rc/abs(rdd):.2f} | 25 ret {n5.iloc[-1]-1:+.1%} | yrs " + " ".join(f"{v:+.0%}" for v in rr.groupby(rr.index.year).apply(lambda x:(1+x).prod()-1).values))
stats_scaled(r, "primary")
# portfolio vol target using own past returns (gross r unscaled, known through t)
for L in (30,60,90):
  for cap in (2.0,3.0):
    pv = r.rolling(L, min_periods=20).std().reindex(C.index)  # r index: returns realised on day t from pos at t-1
    # sim r indexed by day t uses pos(t-1); vol through day t known at close t -> scale pos(t)
    rfull = sim(prim, start="2019-01-01")
    pv = rfull.rolling(L, min_periods=20).std()*np.sqrt(365)
    sc = (0.4/pv).clip(upper=cap).reindex(C.index).fillna(1.0)
    w = prim.mul(sc, axis=0)
    stats_scaled(sim(w), f"voltgt own L{L} cap{cap}")
# cross-check coin-vol based scaling
cv = (R.rolling(30).std()*np.sqrt(365)).where(listed).mean(axis=1)
for cap in (2.0,3.0):
    sc=(0.6/cv).clip(upper=cap).fillna(1.0)
    stats_scaled(sim(prim.mul(sc,axis=0)), f"coinvol tgt cap{cap}")
