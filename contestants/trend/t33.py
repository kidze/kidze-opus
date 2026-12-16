from lab import *
import trendlib as T
def sh(name,W):
    f=fast(W,dd_target=0.2)
    print(f"{name:28s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} turn {f['turn']:.0f} | "," ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()),flush=True)
v=vol_est(30)/np.sqrt(365)
for L in (1,2,3,5,7,10):
    r=np.log(C)-np.log(C).shift(L); z=r/(v*np.sqrt(L))
    sh(f"fast mom L{L} tanh",T.size(np.tanh(z/1.0),C,sscale=1.0))
    sh(f"fast mom L{L} sign",T.size(np.sign(z),C,sscale=1.0))
S=T.blend([np.tanh((np.log(C)-np.log(C).shift(L))/(v*np.sqrt(L))) for L in (2,3,5,7,10)])
sh("blend 2-10 tanh",T.size(S,C,sscale=1.0))
# gross-no-cost
f=fast(T.size(S,C,sscale=1.0),fee=0.0,dd_target=0.2); print("nocost",frow(f))
