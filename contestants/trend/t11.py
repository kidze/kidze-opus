from lab import *
def per(S, **kw):
    W=make_w(S,**kw); wl=W.shift(1).fillna(0)
    p=((wl*(RET-FD)).sum(axis=1)-0.001*W.diff().abs().sum(axis=1).shift(1).fillna(0))
    out=[]
    for a,b in (("2020-01-01","2020-12-31"),("2021-01-01","2021-12-31"),("2022-01-01","2022-12-31"),("2021-09-01","2022-12-31")):
        q=p.loc[a:b]; out.append(q.mean()/q.std()*np.sqrt(365))
    return out
print("name           2020  2021  2022  2021H2-22")
cands={}
for L in (10,20,40,80,160): cands[f"ret{L}"]=sig_ret(L)
for fs in ((5,20),(10,40),(20,80),(40,160)): cands[f"ema{fs}"]=sig_ema(*fs)
for L in (10,20,40,80,160): cands[f"donch{L}"]=sig_donch(L)
for L in (10,20,40,80,160): cands[f"tstat{L}"]=sig_tstat(L)
for k,S in cands.items():
    print(f"{k:14s}", " ".join(f"{x:5.2f}" for x in per(S,sscale=0.5,vspan=60)))
