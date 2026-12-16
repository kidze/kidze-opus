from ev2 import *
from core import ratio_weights, xs_weights
end=pd.Timestamp("2024-01-01",tz="UTC")
P = sum(ratio_weights(B, reb_h=48, hyst=0.25, phase=p) for p in (0,12,24,36))/4
X = sum(xs_weights(B, lbs=(168,336,720), reb_h=48, thr=0.3, phase=p) for p in (0,24))/2
Xr = sum(xs_weights(B, lbs=(168,336,720), reb_h=48, thr=0.3, phase=p, resid=True) for p in (0,24))/2
import lab
def sd(w):
    wh = w.iloc[11::12].copy(); wh.index = wh.index.floor("h"); wh = wh.reindex(lab.C1.index).ffill()
    return lab.sim(wh,fee=0)[0].std()
print('sd P',sd(P),'X',sd(X),'Xr',sd(Xr))
ev(P,"1D",'P',end=end); ev(X,"1D",'X',end=end)
for a in [0.5,0.6,0.7]:
    kx = sd(P)/sd(X)
    ev(a*P+(1-a)*kx*X,"1D",f'risk-blend P {a} + X',end=end)
