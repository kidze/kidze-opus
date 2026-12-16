from ev2 import *
from core import ratio_weights
end=pd.Timestamp("2024-01-01",tz="UTC")
def P(brake):
    # average 4 phases then brake needs held per phase; apply brake inside each phase (approx)
    return sum(ratio_weights(B, reb_h=48, hyst=0.25, phase=p, brake=brake) for p in (0,12,24,36))/4
ev(P(None),"1D",'none',end=end)
for win in [360,720,1440]:
    for k in [0.003,0.004,0.005]:
        ev(P((win,k,0.3)),"1D",f'brake win{win} k{k}',end=end)
