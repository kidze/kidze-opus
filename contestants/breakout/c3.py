import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
print("rows: (fast,slow); cols thr 0.9 1.0 1.1 1.2 1.3")
for fa,sl in [(5,30),(5,60),(10,30),(10,60),(10,120),(20,60),(20,120)]:
    row=[]
    for thr in [0.9,1.0,1.1,1.2,1.3]:
        w = core.make(b, a_fast=fa, a_slow=sl, thr=thr); o,_ = ev(w, rebalance="1D"); row.append(o['calmar'])
    print((fa,sl), " ".join(f"{x:5.2f}" for x in row), flush=True)
