import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
cfgs = {"m.5": dict(filters=F4, mratio=0.5), "m.5/.75": dict(filters=F4, mratio=(0.5,0.75)), "m.75": dict(filters=F4, mratio=0.75), "m1.0": dict(filters=F4, mratio=1.0), "m.5/.75/1": dict(filters=F4, mratio=(0.5,0.75,1.0))}
for k,kw in cfgs.items():
    w = core.make(b, **kw)
    o,_ = ev(w, rebalance="1D"); show(k, o)
    sc = o['scale']
    o2,_ = ev(w, rebalance="1D", fee=0.002, scale=sc); show("   2x cost", o2)
    wl = w.shift(1).fillna(0.0)
    o3,_ = ev(wl, rebalance="1D", scale=sc); show("   5m late", o3)
