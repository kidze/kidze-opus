from lab import *
import trendlib as T
ks=(1.5,2.0,2.5,3.0,3.5)
comp={N:T.blend([T.sig_chan(C,HI,LO,N,k) for k in ks]) for N in (10,20,40,80,160)}
base=T.blend(list(comp.values()))
def sh(name,S,ss):
    W=T.size(S,C,sscale=ss)
    f=fast(W,dd_target=0.2)
    f2=fast(W,start="2020-01-01",end="2021-06-30",dd_target=0.2); f3=fast(W,start="2021-07-01",end="2023-01-01",dd_target=0.2)
    print(f"{name:34s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} CAGR {f['cagr']:+.0%} | H1 Sh {f2['sharpe']:.2f} 21H2-22 Sh {f3['sharpe']:.2f} ", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()),flush=True)
sh("base ss.5",base,0.5)
slow=T.blend([comp[80],comp[160]])
btc_slow=slow["btc"]
for thr in (0.0,-0.5):
    Sg=base.where((base>=0)|(slow.lt(thr)),0)
    for ss in (0.5,1.0): sh(f"shorts only if coin slow<{thr}, ss {ss}",Sg,ss)
    mk=pd.DataFrame({c:btc_slow for c in C.columns})
    Sg=base.where((base>=0)|(mk<thr),0)
    for ss in (0.5,1.0): sh(f"shorts only if BTC slow<{thr}, ss {ss}",Sg,ss)
