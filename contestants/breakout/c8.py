import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
mr=(0.5,0.75,1.0)
def sc(F,f): return tuple((max(1,round(a*f)),max(2,round(s*f)),t) for a,s,t in F)
for tf,f,Ns in [("1h",4,(160,320,640)),("2h",2,(80,160,320)),("4h",1,(40,80,160)),("8h",0.5,(20,40,80)),("12h",1/3,(14,28,56))]:
    w = core.make(b, tf=tf, Ns=Ns, filters=sc(F4,f), mratio=mr)
    o,_ = ev(w, rebalance="1D"); show(f"{tf} time-equivalent filter {sc(F4,f)[0]}..", o)
