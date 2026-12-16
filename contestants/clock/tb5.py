from tb3 import *
zc=lambda m,z:np.minimum(z,2.0)
print("neighbourhood of z-sized book")
for kw in (dict(),dict(A=0.03),dict(A=0.05),dict(thr=0.75),dict(thr=1.25),dict(Lps=(8,12)),dict(Lps=(6,8,10,12,14,16)),dict(Es=tuple(range(17,23))),dict(Es=tuple(range(14,23))),dict(wd=(0,1,2,3,4,5,6))):
    rep(str(kw),manage(signals2(zc,**kw)))
for Ln in (8,12): rep(f"Ln{Ln}",manage(signals2(zc),Ln=Ln))
for c in alts: rep("w/o "+c,manage(signals2(zc,coins=[x for x in alts if x!=c])))
rep("6 coins",manage(signals2(zc,coins=list(COINS))))
