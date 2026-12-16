from lib import *
bars=load_dev()
Ls=(3,6,12,24,48,72)
Zc = zscores2(bars,Ls)
for L,thr,D,T in [(24,4,0.08,36),(48,4,0.09,36),(12,4,0.06,24)]:
  for mt,mm in [(None,"btc"),(0.5,"btc"),(1.0,"btc"),(2.0,"btc"),(1.0,"mean"),(2.0,"mean")]:
    w=port3(bars,Zc,Ls,L,thr=thr,D=D,T=T,mkt_thr=mt,mkt_mode=mm)
    scored(w,bars,tag=f"L{L} thr{thr} D{D} T{T} mkt>{mt} {mm}")
