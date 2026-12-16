from lib import *
bars=load_dev()
Ls=(3,6,12,24,48,72,144,288)
Zc = zscores2(bars,Ls)
for L in [6,12]:
  for thr in [3.5,4.5]:
    for D in [0.03,0.045,0.06]:
      for T in [12,24]:
        w=port2(bars,Zc,Ls,L,thr=thr,D=D,T=T)
        scored(w,bars,tag=f"L{L} thr{thr} D{D} T{T}")
for L in [144,288]:
  for thr in [3,4]:
    for D in [0.10,0.15,0.2]:
      for T in [72,288]:
        w=port2(bars,Zc,Ls,L,thr=thr,D=D,T=T)
        scored(w,bars,tag=f"L{L} thr{thr} D{D} T{T}")
