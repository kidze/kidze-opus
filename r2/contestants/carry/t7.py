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
rx = sim(prim)
for L in (1,2,3,5):
    r = report(unit(-xs_z(C.pct_change(L,fill_method=None))), f"XS reversal {L}d")
    print("  corr", round(r.corr(rx),2))
# blend primary with TS trend50 (vol-scaled)
vol = R.rolling(30).std()*np.sqrt(365)
for L in (50,):
    tr = np.sign(C/C.rolling(L).mean()-1).where(listed).fillna(0)
    trv = (tr*(0.5/vol)).clip(-1,1).fillna(0)/6
    report(trv, f"TS trend{L} voltgt")
    for a in (0.25,0.5):
        report(prim + a*trv, f"primary + {a} TS trend{L} voltgt")
# alt carry-heavy XS: carry with only trend as tiebreak, 4h? test carry weight 2 and mom 60
report(unit((sum(xs_z(C.pct_change(L,fill_method=None)) for L in (45,60,90))/3 + 1.0*c).ewm(span=5,min_periods=1).mean()), "slow mom45-90 + carry")
report(unit((sum(xs_z(C.pct_change(L,fill_method=None)) for L in (7,10,14))/3 + 0.75*sum(-xs_z(F.rolling(L).mean()) for L in (3,5,7))/3).ewm(span=2,min_periods=1).mean()), "fast mom7-14 + carry3-7")
