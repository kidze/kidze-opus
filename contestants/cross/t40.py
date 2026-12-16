from ev2 import *
from core import ratio_weights
end=pd.Timestamp("2024-01-01",tz="UTC")
for h in [1.0,0.75,0.5,0.25,0.0]:
    w = sum(ratio_weights(B, reb_h=48, hyst=0.25, phase=p, hfrac=h) for p in (0,12,24,36))/4
    ev(w,"1D",f'hfrac {h} [to 2022]')
    ev(w,"1D",f'hfrac {h} [full dev]', end=end)
