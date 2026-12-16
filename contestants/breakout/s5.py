import warnings; warnings.filterwarnings("ignore")
from orb import *
for kind,Rm,Hh in [("utc",60,24),("utc",120,16),("us",60,6)]:
    W = build_orb(kind,Rm,Hh,0)
    for fee in [0.0,0.001]:
        o,_ = ev(W, fee=fee, scale=0.05); show(f"{kind} R{Rm} H{Hh} fee{fee} sc.05", o)
