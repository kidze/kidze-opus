import warnings; warnings.filterwarnings("ignore")
from s4 import *
d,_ = feats("4h")
exp1 = lambda f,c: f['expand'][c]>1.0
sets = {
 "A: N40/80/160 M=N/2 k0": [(40,20,0),(80,40,0),(160,80,0)],
 "B: N30/60/90/120/180 mix": [(30,15,0),(60,30,3),(90,45,0),(120,60,5),(180,90,0)],
 "C: N60/120/240 M=N/2": [(60,30,0),(120,60,0),(240,120,0)],
 "D: N48/96/192 M=N/4": [(48,12,0),(96,24,0),(192,48,0)],
}
for name,P in sets.items():
    for fn,fl in [("nofilt",None),("exp>1",exp1)]:
        for rb in ["1D",None]:
            w = d.to_5m(ens("4h",P,fl)); o,_ = ev(w, rebalance=rb); show(f"{name[:26]} {fn} rb{rb}", o)
