import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
def dir_v(vf, mode):
    d = b.resample("4h"); A = core._atr(d,14); D = pd.DataFrame(0.0,index=d.index,columns=d.close.columns)
    atrc = {}
    for c in d.close.columns:
        acc=np.zeros(len(d.index)); cnt=0
        for (fa,sl,thr) in F4:
            oka = (core._atr(d,fa)[c]/core._atr(d,sl)[c]>thr).fillna(False).to_numpy()
            if vf is None: ok = oka
            else:
                v = d.volume[c]; okv = (v.rolling(vf[0]).mean()/v.rolling(vf[1]).mean() > vf[2]).fillna(False).to_numpy()
                ok = okv if mode=="vol" else (oka & okv if mode=="both" else oka | okv)
            for N in (40,80,160):
                for mr in (0.5,0.75,1.0):
                    acc += core._chan(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), N, int(N*mr), ok, ok); cnt+=1
        D[c]=acc/cnt
    return d,D
for tag,vf,mode in [("atr only",None,"atr"),("vol 5/30>1.0",(5,30,1.0),"vol"),("vol 10/60>1.0",(10,60,1.0),"vol"),("vol 5/30>1.2",(5,30,1.2),"vol"),
                    ("atr&vol 5/30>1",(5,30,1.0),"both"),("atr&vol 10/60>1",(10,60,1.0),"both")]:
    d,D = dir_v(vf,mode); W = core.sizing(b,d,D)
    o,_ = ev(d.to_5m(W).fillna(0), rebalance="1D"); show(tag,o)
