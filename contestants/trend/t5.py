from lab import *
ENS = blend([sig_ema(5,20),sig_ema(10,40),sig_ema(20,80),sig_ema(40,160),sig_donch(20),sig_donch(40),sig_donch(80),sig_tstat(20),sig_tstat(40),sig_tstat(80),sig_ret(20),sig_ret(40),sig_ret(80),sig_ret(160)])
def sh(name, S, dd=0.2, **kw):
    f=fast(make_w(S,**kw),dd_target=dd)
    print(f"{name:32s} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} CAGR {f['cagr']:+.0%} turn {f['turn']:.0f} ", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()))
sh("ens sym", ENS)
for ss in (0.75,0.5,0.25,0.0): sh(f"ens short {ss}", ENS, sscale=ss)
# shorts only when ens < -thr
for thr in (0.25,0.5,0.75):
    S = ENS.where(ENS>0, ENS.where(ENS<-thr, 0.0))
    sh(f"ens short only < -{thr}", S)
    sh(f"ens short only < -{thr} x.5", S, sscale=0.5)
print("vol span / tv")
for vs in (10,20,30,60,90): sh(f"vspan {vs}", ENS, sscale=0.5, vspan=vs)
for cap in (1.0,2.0,3.0,10.0): sh(f"cap {cap}", ENS, sscale=0.5, cap=cap)
# equal weight (no vol scaling): emulate by tv/v constant
