from lab import *
A = blend([sig_ema(5,20),sig_ema(10,40),sig_ema(20,80),sig_ema(40,160),sig_donch(20),sig_donch(40),sig_donch(80),sig_tstat(20),sig_tstat(40),sig_tstat(80),sig_ret(20),sig_ret(40),sig_ret(80),sig_ret(160)])
B = blend([sig_chan(N,k) for N in (20,40,55,100) for k in (2,3)])
B2 = blend([sig_chan(N,k) for N in (10,20,40,55,100) for k in (2,2.5,3)])
def sh(name,S,**kw):
    for ss in (1,0.5,0.25,0):
        f=fast(make_w(S,sscale=ss,vspan=60),dd_target=0.2)
        print(f"{name:12s} ss {ss:4}: Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} CAGR {f['cagr']:+.0%} turn {f['turn']:.0f}", " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()))
sh("B",B); sh("B2",B2); sh("A+B",(A+B)/2)
