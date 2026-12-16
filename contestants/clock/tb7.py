from tb3 import *
zc=lambda m,z:np.minimum(z,2.0)
Wn=manage(signals2(zc))
for A,thr in ((0.02,1.5),(0.03,1.5),(0.02,2.0),(0.0,2.0)):
    Wb=manage(signals2(zc,coins=['btc','eth'],A=A,thr=thr))
    rep(f"btceth A{A} thr{thr}",Wb); rep("   night+1.0x",Wn+Wb)
