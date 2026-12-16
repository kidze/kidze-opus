from ev2 import *
from core import xs_weights, ratio_weights
T = ratio_weights(B, reb_h=48, hyst=0.25)
X = xs_weights(B, reb_h=48, resid=True, thr=0.3)
for a in [1.0,0.7,0.5]:
    w = a*T+(1-a)*X*1.0
    ev(w,"1D",f'blend ts {a}')
    ev(w,"1D",f'  full dev', end=None) if False else None
F = ratio_weights(B, lbs=(72,96,120,168,240), reb_h=24, hyst=0.25)
ev(F,"1D",'fast ratio')
F2 = ratio_weights(B, lbs=(168,336,720,1080), reb_h=72, hyst=0.0)
ev(F2,"1D",'slow ratio')
F3 = 0.5*T+0.5*F
ev(F3,"1D",'ts+fast')
