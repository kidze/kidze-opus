from lab import *
ENS = blend([sig_ema(5,20),sig_ema(10,40),sig_ema(20,80),sig_ema(40,160),sig_donch(20),sig_donch(40),sig_donch(80),sig_tstat(20),sig_tstat(40),sig_tstat(80),sig_ret(20),sig_ret(40),sig_ret(80),sig_ret(160)])
def sh(name,W,dd=0.2):
    f=fast(W,dd_target=dd); 
    f2=fast(W,start="2020-01-01",end="2021-06-30",dd_target=dd); f3=fast(W,start="2021-07-01",end="2023-01-01",dd_target=dd)
    print(f"{name:34s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} CAGR {f['cagr']:+.0%} | 20-21H1 Sh {f2['sharpe']:.2f}  21H2-22 Sh {f3['sharpe']:.2f} ", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()))
base=make_w(ENS,sscale=0.5,vspan=60)
sh("base",base)
btc=C["btc"]
for ma in (100,200):
    reg=(btc>btc.rolling(ma).mean()).astype(float)
    for lo in (0.0,0.5):
        Wl=make_w(ENS,lscale=1,sscale=0,vspan=60); Ws=make_w(ENS,lscale=0,sscale=1,vspan=60)
        # longs scaled lo when bear regime; shorts only in bear regime (x0.5) or tiny otherwise
        W=Wl.mul(reg+(1-reg)*lo,axis=0)+Ws.mul((1-reg)*0.7+reg*0.2,axis=0)
        sh(f"regime ma{ma} longbear {lo}",W)
# equal-weight (no vol scaling)
S=ENS.where(listed); n=listed.sum(axis=1)
W=S.where(S>0,S*0.5).div(n,axis=0)*0.3
sh("no vol scaling",W)
# vol exponent
v=vol_est(60)
for e in (0.5,1.0,1.5):
    S2=S.where(S>0,S*0.5)
    W=S2*(0.15/v)**e/ (0.15/v.median().median())**(e-1) ; W=W.div(n,axis=0)
    sh(f"vol exponent {e}",W)
