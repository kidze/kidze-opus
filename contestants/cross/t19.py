from ev2 import *
from core import ratio_weights
for reb_h in [24,48,72]:
    for hy in [0.0,0.25,0.5]:
        for R in [None,"1D","3D"]:
            if R=="3D" and reb_h==24: continue
            w = ratio_weights(B, reb_h=reb_h, hyst=hy)
            ev(w, R, f'reb{reb_h} hy{hy} R={R}')
