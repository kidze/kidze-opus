from lab import *
import trendlib as T
ks=(1.5,2.0,2.5,3.0,3.5)
def sh(name,S,ss=0.5):
    W=T.size(S,C,sscale=ss)
    f=fast(W,dd_target=0.2)
    f2=fast(W,start="2020-01-01",end="2021-06-30",dd_target=0.2); f3=fast(W,start="2021-07-01",end="2023-01-01",dd_target=0.2)
    print(f"{name:30s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} CAGR {f['cagr']:+.0%} | H1 Sh {f2['sharpe']:.2f} 21H2-22 Sh {f3['sharpe']:.2f} ", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()),flush=True)
def B(Ns,ks=ks): return T.blend([T.sig_chan(C,HI,LO,N,k) for N in Ns for k in ks])
for Ns in ((10,20,40,80,160),(20,40,80,160,320),(10,20,40,80,160,320),(40,80,160,320),(160,),(320,),(160,320)):
    sh(f"Ns {Ns}",B(Ns))
for kk in ((3,4,5,6),(2,3,4,6,8)):
    sh(f"wide stops {kk} Ns 80,160,320",B((80,160,320),kk))
