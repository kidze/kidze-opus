from labx import *
def ens(K):
    k=lambda x:int(round(x*K))
    return blend([sig_ema(k(5),k(20)),sig_ema(k(10),k(40)),sig_ema(k(20),k(80)),sig_ema(k(40),k(160)),sig_donch(k(20)),sig_donch(k(40)),sig_donch(k(80)),sig_tstat(k(20)),sig_tstat(k(40)),sig_tstat(k(80)),sig_ret(k(20)),sig_ret(k(40)),sig_ret(k(80)),sig_ret(k(160))])
S=ens(K)
for ss in (1,0.5,0):
    f=fast(make_w(S,sscale=ss),dd_target=0.2)
    print(TF, ss, frow(f))
