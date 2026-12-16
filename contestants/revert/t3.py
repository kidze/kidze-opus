from lib import *
bars=load_dev()
Ls=(24,48,72,96,144,288)
Zc = zscores(bars,Ls)
for L in Ls:
  Zs=[Zc[0][Ls.index(L)]]
  for thr in [3,4,5]:
    for T in [24,72,144]:
        w=port_weights(bars,Ls=(L,),thr=thr,T=T,w0=0.5,gmax=1.5,Zc=(Zs,Zc[1]))
        scored(w,bars,tag=f"L{L} thr{thr} T{T}")
