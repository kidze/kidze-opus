from lib import *
bars=load_dev()
Ls=(12,24,48,72,144)
Zc = zscores2(bars,Ls)
for L in [24,48,72]:
  for thr in [3,4]:
    for D in [0.05,0.07,0.09,0.12]:
      for T in [24,48]:
        w=port2(bars,Zc,Ls,L,thr=thr,D=D,T=T)
        scored(w,bars,tag=f"L{L} thr{thr} D{D} T{T}")
