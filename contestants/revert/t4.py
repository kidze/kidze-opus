from lib import *
bars=load_dev()
Ls=(24,48,72)
Zc = zscores(bars,Ls)
for L,thr in [(48,4),(72,4.5),(24,4.5)]:
  Zs=[Zc[0][Ls.index(L)]]
  for T in [36,72]:
   for sl in [0,1.5,2.5]:
    for tp in [0,1.0,2.0]:
        w=port_weights(bars,Ls=(L,),thr=thr,T=T,sl=sl,tp=tp,w0=0.5,gmax=1.5,Zc=(Zs,Zc[1]))
        scored(w,bars,tag=f"L{L} thr{thr} T{T} sl{sl} tp{tp}")
