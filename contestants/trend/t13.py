from lab import *
print("N k : Cal Sh | short .5   | per-year(sym .5)")
for N in (10,20,40,55,100):
    for k in (2,3,4,6):
        S=sig_chan(N,k)
        f1=fast(make_w(S,sscale=1,vspan=60),dd_target=0.2); f2=fast(make_w(S,sscale=0.5,vspan=60),dd_target=0.2)
        print(N,k, f"{f1['calmar']:.2f} {f1['sharpe']:.2f} | {f2['calmar']:.2f} {f2['sharpe']:.2f}", " ".join(f"{kk[2:]}:{v:+.0%}" for kk,v in f2['py'].items()))
