from kel import *
MR=(0.5,0.75,1.0)
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
d,DD = core.directions(b, "4h", Ns=(40,80,160), mratio=MR, filters=F4)
for spans,ks,kx in [((20,40,80,160),(1.0,2.0),1.0),((40,80,160),(2.0,),1.0),((20,40,80),(1.0,2.0),0.0)]:
    d2,DK = kel_dirs(b, spans=spans, ks=ks, kx=kx)
    for tag,D in [("kel",DK),("blend50",0.5*DD+0.5*DK)]:
        W = core.sizing(b,d,D); o,_ = ev(d.to_5m(W).fillna(0), rebalance="1D"); show(f"{tag} {spans} {ks} kx{kx}", o)
        if tag=="blend50":
            o2,_ = ev(d.to_5m(W).fillna(0), rebalance="1D", fee=0.002, scale=o['scale']); show("    2x cost", o2)
