from lab import *
import trendlib as T
from numba import njit
@njit(cache=True)
def chan2(close, high, low, atr, N, k, pyr, cap):
    n=len(close); pos=np.zeros(n); st=0; ext=0.0; ent=0.0
    for i in range(N,n):
        if close[i]!=close[i] or atr[i]!=atr[i]:
            pos[i]=0.0; st=0; continue
        hh=-1e300; ll=1e300
        for j in range(i-N,i):
            if high[j]>hh: hh=high[j]
            if low[j]<ll: ll=low[j]
        if st==0:
            if close[i]>hh: st=1; ext=close[i]; ent=close[i]
            elif close[i]<ll: st=-1; ext=close[i]; ent=close[i]
        elif st==1:
            if close[i]>ext: ext=close[i]
            if close[i]<ext-k*atr[i]:
                st=0
                if close[i]<ll: st=-1; ext=close[i]; ent=close[i]
        else:
            if close[i]<ext: ext=close[i]
            if close[i]>ext+k*atr[i]:
                st=0
                if close[i]>hh: st=1; ext=close[i]; ent=close[i]
        m=1.0
        if st!=0:
            gain=st*(close[i]-ent)/atr[i]
            m=1.0+pyr*min(max(gain,0.0),cap)
        pos[i]=st*m
    return pos
def sigc(N,k,pyr,cap):
    out=pd.DataFrame(0.0,index=C.index,columns=COINS)
    for c in COINS:
        pc=C[c].shift(1); tr=np.maximum(HI[c]-LO[c],np.maximum((HI[c]-pc).abs(),(LO[c]-pc).abs())); atr=tr.rolling(20).mean()
        out[c]=chan2(C[c].to_numpy(float),HI[c].to_numpy(float),LO[c].to_numpy(float),atr.to_numpy(float),N,float(k),pyr,cap)
    return out
def sh(name,S,ss=0.5):
    W=T.size(S,C,sscale=ss,cap=3.0)
    f=fast(W,dd_target=0.2)
    f2=fast(W,start="2020-01-01",end="2021-06-30",dd_target=0.2); f3=fast(W,start="2021-07-01",end="2023-01-01",dd_target=0.2)
    print(f"{name:30s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} CAGR {f['cagr']:+.0%} | H1 Sh {f2['sharpe']:.2f} 21H2-22 Sh {f3['sharpe']:.2f} ", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()),flush=True)
ks=(1.5,2.0,2.5,3.0,3.5)
for pyr,cap in ((0,0),(0.1,10),(0.2,10),(0.3,10),(0.2,5),(0.4,5)):
    S=T.blend([sigc(N,k,pyr,cap) for N in (10,20,40,80,160) for k in ks])
    sh(f"pyramid {pyr} cap {cap}",S)
