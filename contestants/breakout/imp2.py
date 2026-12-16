from imp import *
for m in [2.5,3.0,3.5,4.0]:
    for q in [0.67,0.75,0.9]:
        for H in [8,16]:
            w = build_imp("4h",m,H,0,q=q); o,_ = ev(w, rebalance="1D"); show(f"imp4h m{m} q{q} H{H}", o)
