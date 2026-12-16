from labx import *
import trendlib as T
print(TF, K)
def sh(name,S,ss=0.5):
    W=T.size(S,C,sscale=ss,vspan=60*int(K))
    f=fast(W,dd_target=0.2)
    f2=fast(W,start="2020-01-01",end="2021-06-30",dd_target=0.2); f3=fast(W,start="2021-07-01",end="2023-01-01",dd_target=0.2)
    print(f"{name:30s} Sh {f['sharpe']:.2f} turn {f['turn']:.0f} | H1 Sh {f2['sharpe']:.2f} 21H2-22 Sh {f3['sharpe']:.2f} ", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()),flush=True)
for Nd in ((1,2),(2,4),(4,8),(8,16),(16,32)):
    Ns=[int(n*K) for n in Nd]
    S=T.blend([T.sig_chan(C,HI,LO,N,k,int(20*K)) for N in Ns for k in (2.0,3.0)])
    sh(f"4h chan days {Nd}",S)
