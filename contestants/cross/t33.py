from ev2 import *
from core import ratio_weights, xs_weights
end=pd.Timestamp("2024-01-01",tz="UTC")
def ens(reb,phs,**kw): return sum(ratio_weights(B, reb_h=reb, phase=p, **kw) for p in phs)/len(phs)
P = ens(48,(0,12,24,36),hyst=0.25)
S = ens(72,(0,24,48),hyst=0.25,lbs=(168,336,720,1080))
S2 = ens(72,(0,24,48),hyst=0.25,lbs=(240,336,480,720,1080,1440))
X = sum(xs_weights(B, reb_h=48, resid=True, thr=0.3, phase=p) for p in (0,24))/2
ev(P,"1D",'primary ens',end=end)
ev(S,"1D",'slow 4lb',end=end)
ev(S2,"1D",'slow 6lb',end=end)
ev(0.7*P+0.3*X,"1D",'0.7P+0.3X',end=end)
ev(0.5*P+0.5*S,"1D",'P+S',end=end)
