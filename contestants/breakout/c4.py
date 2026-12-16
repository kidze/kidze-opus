import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
def run(tag, **kw):
    w = core.make(b, **kw); o,_ = ev(w, rebalance="1D"); show(tag, o); return o
run("single 10/60>1.0", filters=((10,60,1.0),))
run("none", filters=None)
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
run("bag4", filters=F4)
F6 = ((5,30,1.0),(5,30,1.1),(5,60,1.0),(5,60,1.1),(10,30,1.0),(10,60,1.0))
run("bag6", filters=F6)
F9 = tuple((a,s,t) for a,s in [(5,30),(5,60),(10,30),(10,60)] for t in [0.9,1.0,1.1])
run("bag12 (thr .9-1.1)", filters=F9)
for Ns in [(60,120,240),(40,60,80,120,160)]:
    run(f"bag4 Ns{Ns}", filters=F4, Ns=Ns)
for m in [0.5,0.75]:
    run(f"bag4 m{m}", filters=F4, mratio=m)
