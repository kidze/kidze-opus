from s1 import *
import itertools
res=[]
for tf,Ns in [("4h",[30,60,90,120,180]),("1h",[120,240,360,480])]:
    for N in Ns:
        for mr in [0.25,0.5]:
            for k in [0,3,5]:
                w = build(tf, N, int(N*mr), k)
                o,_ = ev(w, rebalance="1D"); show(f"{tf} N{N} M{int(N*mr)} k{k}", o)
