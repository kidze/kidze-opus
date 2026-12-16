import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
DON = dict(kind="donchian", spans=(40,80,160), mratio=(0.5,0.75,1.0), filters=F4)
def phased(base, offs=(0,1,2,3), **kw):
    return sum(core.make(b, tf="4h", offset_h=o, **base, **kw) for o in offs)/len(offs)
for tag,base,kw in [("full",DON,{}),("no ATR-expansion filter",{**DON,"filters":None},{}),("no portfolio vol cap",DON,dict(pvol=None)),("long only",{**DON,"shorts":False},{}),
                    ("pvol 0.03",DON,dict(pvol=0.03)),("pvol 0.06",DON,dict(pvol=0.06)),("vwin 60",DON,dict(vwin=60)),("tgt 0.01 cap 2",DON,dict(tgt=0.01,cap=2.0))]:
    w = phased(base, **kw); o,_ = ev(w, rebalance="1D"); show(tag,o)
