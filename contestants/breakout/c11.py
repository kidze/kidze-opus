import warnings; warnings.filterwarnings("ignore")
from lib import *
import core, time
b = bars()
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
DON = dict(kind="donchian", spans=(40,80,160), mratio=(0.5,0.75,1.0), filters=F4)
KEL = dict(kind="keltner", spans=(20,40,80,160), ks=(1.0,2.0), kx=1.0, filters=F4)
def phased(base, offs=(0,1,2,3)):
    return sum(core.make(b, tf="4h", offset_h=o, **base) for o in offs)/len(offs)
t=time.time()
WD = phased(DON); print("t", time.time()-t)
WK = phased(KEL)
for tag,w in [("donchian 4-phase",WD),("keltner 4-phase",WK),("blend",0.5*WD+0.5*WK)]:
    o,_ = ev(w, rebalance="1D"); show(tag, o)
    o2,_ = ev(w, rebalance="1D", fee=0.002, scale=o['scale']); show("    2x cost", o2)
    o3,_ = ev(w.shift(1).fillna(0), rebalance="1D", scale=o['scale']); show("    5m late", o3)
WD.to_pickle("/tmp/wd.pkl") if False else None
