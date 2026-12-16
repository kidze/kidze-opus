from ev2 import *
from core import ratio_weights
for bw in [360,720,1440,2160]:
    w = ratio_weights(B, reb_h=48, hyst=0.25, beta_win=bw)
    ev(w,"1D",f'beta_win {bw}')
for vw in [360,1440]:
    w = ratio_weights(B, reb_h=48, hyst=0.25, vol_win=vw)
    ev(w,"1D",f'vol_win {vw}')
w = ratio_weights(B, reb_h=48, hyst=0.25, invvol=True); ev(w,"1D",'invvol')
for lbs in [(168,336,720),(120,168,240,336,480,720,1080),(240,336,480,720,1080)]:
    w = ratio_weights(B, reb_h=48, hyst=0.25, lbs=lbs); ev(w,"1D",f'lbs {lbs}')
