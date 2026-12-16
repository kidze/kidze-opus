import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
def run(tag, **kw):
    w = core.make(b, **kw); o,_ = ev(w, rebalance="1D"); show(tag, o); return o['calmar']
print("--- filter")
for thr in [None,0.9,1.0,1.1,1.2]: run(f"thr {thr}", thr=thr)
print("--- Ns")
for Ns in [(30,60,120),(40,80,160),(60,120,240),(20,40,80,160,320),(40,60,80,120,160)]: run(f"Ns {Ns}", Ns=Ns)
print("--- mratio")
for m in [0.25,0.5,0.75]: run(f"m {m}", mratio=m)
print("--- pvol")
for pv in [0.02,0.03,0.04,0.06,0.09,None]: run(f"pvol {pv}", pvol=pv)
print("--- vwin/cov")
for vw in [15,30,60]:
    for cw in [30,60,120]: run(f"vwin{vw} cov{cw}", vwin=vw, covwin=cw)
print("--- tf")
for tf,Ns in [("1h",(160,320,640)),("2h",(80,160,320)),("4h",(40,80,160)),("8h",(20,40,80)),("12h",(14,28,56)),("1D",(10,20,40))]:
    run(f"tf {tf} {Ns}", tf=tf, Ns=Ns)
