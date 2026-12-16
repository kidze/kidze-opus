from lib import *
bars=load_dev()
Zc = zscores(bars,(12,24,48))
Zc1 = {L: (([Zc[0][i]]), Zc[1]) for i,L in enumerate((12,24,48))}
for Ls in [(24,),(48,),(12,24,48)]:
  Zs=[Zc[0][(12,24,48).index(L)] for L in Ls]
  for thr in [3.5,4,5]:
    for T in [24,48]:
      for gmax in [1.5,3]:
        w=port_weights(bars,Ls=Ls,thr=thr,T=T,w0=0.5,gmax=gmax,Zc=(Zs,Zc[1]))
        scored(w,bars,tag=f"Ls{Ls} thr{thr} T{T} g{gmax}")
