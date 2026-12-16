import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()

@njit(cache=True)
def _kel(close, ema, atr, k, kx, okL, okS):
    n = len(close); d = np.zeros(n); pos = 0
    for i in range(n):
        if np.isnan(close[i]) or np.isnan(atr[i]) or np.isnan(ema[i]):
            d[i]=0; pos=0; continue
        if pos == 1 and close[i] < ema[i] - kx*atr[i]: pos = 0
        elif pos == -1 and close[i] > ema[i] + kx*atr[i]: pos = 0
        if pos == 0:
            if close[i] > ema[i] + k*atr[i] and okL[i]: pos = 1
            elif close[i] < ema[i] - k*atr[i] and okS[i]: pos = -1
        d[i] = pos
    return d

def kel_dirs(bars, tf="4h", spans=(40,80,160), ks=(2.0,), kx=0.0, filters=((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))):
    d = bars.resample(tf); A = core._atr(d,14); cache={}
    def atr(n):
        if n not in cache: cache[n]=core._atr(d,n)
        return cache[n]
    D = pd.DataFrame(0.0,index=d.index,columns=d.close.columns)
    for c in d.close.columns:
        acc=np.zeros(len(d.index)); cnt=0
        for fa,sl,thr in filters:
            ok = (atr(fa)[c]/atr(sl)[c]>thr).fillna(False).to_numpy()
            for sp in spans:
                ema = d.close[c].ewm(span=sp,adjust=False).mean().to_numpy()
                for k in ks:
                    acc += _kel(d.close[c].to_numpy(), ema, A[c].to_numpy(), float(k), float(kx), ok, ok); cnt+=1
        D[c]=acc/cnt
    return d,D
if __name__=="__main__":
    for spans in [(20,40,80),(40,80,160)]:
        for ks in [(1.0,),(2.0,),(3.0,),(1.0,2.0,3.0)]:
            for kx in [0.0,1.0]:
                d,D = kel_dirs(b, spans=spans, ks=ks, kx=kx)
                W = core.sizing(b,d,D)
                o,_ = ev(d.to_5m(W).fillna(0), rebalance="1D"); show(f"kel spans{spans} ks{ks} kx{kx}", o)
