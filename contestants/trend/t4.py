from lab import *
def show(name, S, **kw):
    out=[]
    for ls,ss in ((1,1),(1,0.5),(1,0)):
        f=fast(make_w(S,lscale=ls,sscale=ss,**kw),dd_target=0.2)
        out.append(f"{f['calmar']:.2f}/{f['sharpe']:.2f}")
    f=fast(make_w(S),dd_target=0.2)
    print(f"{name:28s}", out, "turn %.0f"%f['turn'], " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items()))
for L in (10,20,40,80,160): show(f"retsign {L}", sig_ret(L))
for L in (10,20,40,80,160): show(f"rettanh {L}", sig_ret(L,"tanh"))
for fs in ((5,20),(10,40),(20,80),(40,160),(10,30),(20,60),(30,100)): show(f"ema {fs}", sig_ema(*fs))
for L in (10,20,40,80,160): show(f"donch {L}", sig_donch(L))
for L in (10,20,40,80,160): show(f"tstat {L}", sig_tstat(L))
print("blends")
show("ret sign 20-160", blend([sig_ret(L) for L in (20,40,80,160)]))
show("ret sign 10-320x8", blend([sig_ret(int(L)) for L in np.geomspace(10,320,8)]))
show("ret tanh 10-320x8", blend([sig_ret(int(L),'tanh') for L in np.geomspace(10,320,8)]))
show("ema 4-pairs", blend([sig_ema(*p) for p in ((5,20),(10,40),(20,80),(40,160))]))
show("donch 4", blend([sig_donch(L) for L in (10,20,40,80)]))
show("donch 5", blend([sig_donch(L) for L in (10,20,40,80,160)]))
show("tstat 4", blend([sig_tstat(L) for L in (10,20,40,80,160)]))
show("all three", blend([sig_ema(10,40),sig_ema(20,80),sig_donch(20),sig_donch(40),sig_tstat(40),sig_tstat(80)]))
