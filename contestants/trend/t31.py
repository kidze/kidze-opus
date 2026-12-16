from lab import *
import trendlib as T
SB = T.signal_B(C,HI,LO)
W0 = T.size(SB,C,sscale=0.5)
def sh(name,W,full=False):
    f=fast(W,dd_target=0.2)
    f2=fast(W,start="2020-01-01",end="2021-06-30",dd_target=0.2); f3=fast(W,start="2021-07-01",end="2023-01-01",dd_target=0.2)
    print(f"{name:34s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} CAGR {f['cagr']:+.0%} | 20-21H1 Sh {f2['sharpe']:.2f} 21H2-22 Sh {f3['sharpe']:.2f} ", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()),flush=True)
sh("base",W0)
btc=C["btc"]; rb=np.log(btc).diff()
mk = np.log(C).diff().mean(axis=1)   # equal-weight market return
# G2 efficiency ratio of market
for L in (20,40,60):
    cum = mk.rolling(L).sum().abs(); path = mk.abs().rolling(L).sum(); er = cum/path
    for lo_ in (0.3,0.5):
        g = (er/er.rolling(250,min_periods=60).median()).clip(0,1.5)
        sh(f"ER{L} gate (rel to median) pw",W0.mul(g.clip(0.3,1.2).fillna(1),axis=0))
# G1 vol-state
v20=mk.rolling(20).std(); v120=mk.rolling(120).std()
g=(v20/v120).clip(0.5,1.5)
sh("volratio up = more risk", W0.mul(g.fillna(1),axis=0))
sh("volratio up = less risk", W0.mul((1/g).fillna(1),axis=0))
# G3 breadth
br = SB.where(listed).abs().mean(axis=1)
sh("breadth |S| gate", W0.mul((0.5+br).fillna(1),axis=0))
# G4 equity meta trend
wl=W0.shift(1).fillna(0); pn=(wl*(RET-FD)).sum(axis=1)
for L in (30,60,120):
    eq=pn.rolling(L).sum()
    sh(f"meta equity {L}d >0 else 0.4", W0.mul(np.where(eq.shift(1)>0,1.0,0.4),axis=0))
