from pf import *
import pf
P = [(40,20,0),(80,40,0),(160,80,0)]
exp1 = lambda d,f,c: ((f['expand'][c]>1.0),(f['expand'][c]>1.0))
d,D = ens_dir("4h",P,exp1)
for covwin in [30,60,120]:
    for pv in [0.02,0.03,0.04,0.06,0.09]:
        W = sized(d,D,pvol=pv,covwin=covwin)
        o,_ = ev(d.to_5m(W), rebalance="1D"); show(f"cov{covwin} pvol={pv}", o)
