from ev2 import *
from core import xs_weights, ratio_weights
for reb_h in [24,48]:
    for thr in [0.0,0.3]:
        for R in [None,"1D"]:
            w = xs_weights(B, reb_h=reb_h, thr=thr)
            ev(w,R,f'XS raw reb{reb_h} thr{thr} R={R}')
w = xs_weights(B, reb_h=48, resid=True); ev(w,"1D",'XS resid reb48 R=1D')
