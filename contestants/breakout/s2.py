from s1 import *
for tf,N,k in [("4h",40,3),("4h",80,3),("1D",20,3),("1D",10,3)]:
    w = build(tf, N, N//2, k)
    print("maxgross", w.abs().sum(axis=1).max())
    for rb in [None,"1D","4h"]:
        o,_ = ev(w, rebalance=rb); show(f"{tf} N{N} k{k} rb{rb}", o)
