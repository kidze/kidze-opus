from lab import *
import trendlib as T
ks=(1.5,2.0,2.5,3.0,3.5)
comp={N:T.blend([T.sig_chan(C,HI,LO,N,k) for k in ks]) for N in (10,20,40,80,160)}
def sh(name,S,ss=0.5):
    W=T.size(S,C,sscale=ss)
    f=fast(W,dd_target=0.2)
    f2=fast(W,start="2020-01-01",end="2021-06-30",dd_target=0.2); f3=fast(W,start="2021-07-01",end="2023-01-01",dd_target=0.2)
    print(f"{name:34s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} CAGR {f['cagr']:+.0%} | 20-21H1 Sh {f2['sharpe']:.2f} 21H2-22 Sh {f3['sharpe']:.2f} ", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()),flush=True)
base=T.blend(list(comp.values())); sh("base",base)
slow=T.blend([comp[80],comp[160]])
fast_=T.blend([comp[10],comp[20],comp[40]])
for thr in (0.0,):
    agree=(np.sign(fast_)==np.sign(slow)).astype(float)
    # fast signal only counts when slow agrees or slow is flat/zero
    ok=((fast_*slow)>=0)
    S=(fast_.where(ok,0)*3+slow*2)/5; sh("fast gated by slow agree",S)
    S=(fast_.where(ok,0)+slow)/2; sh("fast gated, equal split",S)
# multiplicative: weight=|slow| mix
S=base*(0.5+0.5*slow.abs()); sh("base*(0.5+0.5|slow|)",S)
sh("slow only",slow); sh("fast only",fast_)
# long entries need price above 100d MA
ma=C.rolling(100).mean()
S=base.where(((base>0)&(C>ma))|((base<0)&(C<ma))|(base==0),0); sh("base & price vs MA100",S)
S=base.where(((base>0)&(C>ma))|(base<=0),0); sh("longs need > MA100, shorts free",S)
ma=C.rolling(50).mean()
S=base.where(((base>0)&(C>ma))|((base<0)&(C<ma))|(base==0),0); sh("base & price vs MA50",S)
