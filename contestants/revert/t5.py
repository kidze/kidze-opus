from lib import *
bars=load_dev()
Ls=(24,48,72)
Zc = zscores(bars,Ls)
for L in [24,48,72]:
  Zs=[Zc[0][Ls.index(L)]]
  for thr in [4,5]:
    for T in [12,24,48]:
        w=port_weights(bars,Ls=(L,),thr=thr,T=T,w0=0.5,gmax=1.5,Zc=(Zs,Zc[1]),long=False,short=True)
        scored(w,bars,tag=f"SHORT L{L} thr{thr} T{T}")
