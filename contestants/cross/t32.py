from ev2 import *
from core import ratio_weights
end=pd.Timestamp("2024-01-01",tz="UTC")
for reb,phs in [(48,(0,12,24,36)),(48,(0,24)),(72,(0,24,48)),(24,(0,)),(96,(0,24,48,72))]:
    w = sum(ratio_weights(B, reb_h=reb, hyst=0.25, phase=p) for p in phs)/len(phs)
    ev(w,"1D",f'reb{reb} phases {phs}', end=end)
