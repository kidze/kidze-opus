import warnings; warnings.filterwarnings("ignore")
from lib import *
import importlib.util, sys
name = sys.argv[1]
spec = importlib.util.spec_from_file_location(name, name+".py"); m = importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m)
b = bars()
w = m.make_weights(b)
print("== ", m.NAME)
o,r = ev(w, start="2020-01-01", end="2024-01-01", rebalance="1D"); show("official dev 2020-23", o); sc=o['scale']
o,_ = ev(w, start="2020-01-01", end="2023-01-01", rebalance="1D", scale=sc); show("  same scale 2020-22", o)
o,_ = ev(w, start="2023-01-01", end="2024-01-01", rebalance="1D", scale=sc); show("  same scale 2023", o)
o2,_ = ev(w, rebalance="1D", fee=0.002, end="2024-01-01", scale=sc); show("  2x cost", o2)
o3,_ = ev(w.shift(1).fillna(0), rebalance="1D", end="2024-01-01", scale=sc); show("  5m late", o3)
print("-- per coin alone (own 20% scale, 2020-23)")
for c in COINS:
    wc = w.copy()
    for x in COINS:
        if x!=c: wc[x]=0.0
    o2,_ = ev(wc, rebalance="1D", end="2024-01-01"); show("  only "+c, o2)
print("-- leave one out")
for c in COINS:
    wc = w.copy(); wc[c]=0.0
    o2,_ = ev(wc, rebalance="1D", end="2024-01-01"); show("  without "+c, o2)
nav = r.nav
q = nav.resample("QS").last(); q = (q/q.shift(1)-1).dropna()
print("positive quarters", int((q>0).sum()), "of", len(q), " worst quarter", round(q.min(),3))
