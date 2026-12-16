from lib import *
bars=load_dev()
for L in [12,24,48]:
  for thr in [3,4,5]:
    for T in [12,48,96]:
        w=panic_weights(bars,L=L,thr=thr,T=T,cool=T,w0=0.5)
        evalw(w,bars,tag=f"L{L} thr{thr} T{T}")
