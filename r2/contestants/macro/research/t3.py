import warnings; warnings.filterwarnings("ignore")
from lib import *
ma = lambda s, n: s.rolling(n, min_periods=n).mean()
regs = pd.read_pickle("regs.pkl")
X2 = X.ffill()
def trendvote(ns=(20, 50, 100, 200)):
    return sum((C > ma(C, n)).astype(float) for n in ns).where(C.notna()) / len(ns)
tv = trendvote()
tr50 = (C > ma(C, 50)).astype(float).where(C.notna())
def macro(keys):
    return sum(regs[k].astype(float).fillna(0) for k in keys) / len(keys)
sets = {
 "eq": ["ndx>ma50", "spx>ma20"],
 "eq+vix": ["ndx>ma50", "vix<ma20"],
 "eq+vix+stab": ["ndx>ma50", "vix<ma20", "stab_g60>0"],
 "eq+vix+stab+fng": ["ndx>ma50", "vix<ma20", "stab_g60>0", "fng30>ma90"],
 "eq+vix+stab+mvrv": ["ndx>ma50", "vix<ma20", "stab_g60>0", "mvrv>ma200"],
 "all6": ["ndx>ma50", "vix<ma20", "stab_g60>0", "mvrv>ma200", "fng30>ma90", "prem7>0"],
 "eq2+vix2+stab2": ["ndx>ma20", "ndx>ma50", "vix<ma20", "vix<ma50", "stab_g30>0", "stab_g90>0"],
}
for nm, keys in sets.items():
    m = macro(keys)
    for tn, t in (("tr50", tr50), ("tv", tv)):
        report((t.mul(m, axis=0) / 6), f"{nm}*{tn}")
        # threshold version: trend on and macro >= 0.5
    report(tv.mul((m >= 0.5).astype(float), axis=0) / 6, f"{nm}>=.5*tv")
