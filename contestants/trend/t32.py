from lab import *
import trendlib as T
def sh(name,W):
    f=fast(W,dd_target=0.2)
    print(f"{name:28s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} | "," ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()),flush=True)
print("TS mean reversion (fade L-day z)")
for L in (2,3,5,10,20):
    r=np.log(C)-np.log(C).shift(L); v=vol_est(30)/np.sqrt(365)
    z=r/(v*np.sqrt(L))
    for zc in (1.0,):
        S=-np.tanh(z/zc)
        sh(f"fade L{L}",T.size(S,C,sscale=1.0))
# Bollinger: close vs rolling mean/std
for L in (10,20,40):
    m=C.rolling(L).mean(); s=C.rolling(L).std(); z=(C-m)/s
    sh(f"boll fade L{L}", T.size((-z/2).clip(-1,1),C,sscale=1.0))
    sh(f"boll fade ext only L{L}", T.size((-(z.where(z.abs()>2,0))/3).clip(-1,1),C,sscale=1.0))
# RSI-ish: fade when 3d return extreme on top of 'weak trend'
