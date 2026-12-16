import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
regs = pd.read_pickle("regs.pkl")
def macro(keys): return sum(regs[k].astype(float).fillna(0) for k in keys) / len(keys)
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
iv = (1 / vol).where(C.notna()); iv = iv.div(iv.sum(1), axis=0)
K1 = ["ndx>ma50", "vix<ma20", "stab_g60>0", "mvrv>ma200"]
K2 = ["ndx>ma50", "vix<ma20", "stab_g60>0"]
K3 = ["ndx>ma50", "spx>ma20", "vix<ma20", "vix<ma50", "stab_g30>0", "stab_g60>0", "stab_g90>0", "mvrv>ma200"]
for kn, K in (("K1", K1), ("K2", K2), ("K3", K3)):
    m = macro(K)
    for n in (30, 50, 70):
        up = (C > ma(C, n)).astype(float).where(C.notna()); dn = (C < ma(C, n)).astype(float).where(C.notna())
        report(up.mul(m, axis=0) / 6, f"{kn} L n{n} EW")
        report(up.mul(m, axis=0) * iv, f"{kn} L n{n} IV")
        report((up.mul(m, axis=0) - dn.mul(1 - m, axis=0)) * iv, f"{kn} LS n{n} IV")
        report((up.mul(m, axis=0) - 0.5 * dn.mul(1 - m, axis=0)) * iv, f"{kn} L+.5S n{n} IV")
