from lib import *
bars=load_dev()
Ls=(12,24,48,72)
Zc = zscores2(bars,Ls)
base=[(12,4,.06,36),(24,4,.08,48),(48,4,.09,48),(72,4,.10,48)]
for name,specs in [("both",base),("D only (thr0)",[(L,0.0,D,T) for L,t,D,T in base]),("z only (D=0)",[(L,t,0.0,T) for L,t,D,T in base]),
                   ("z3 + D",[(L,3.0,D,T) for L,t,D,T in base]),("z5 + D",[(L,5.0,D,T) for L,t,D,T in base]),
                   ("thr4 D-2%",[(L,t,D-0.02,T) for L,t,D,T in base]),("thr4 D+3%",[(L,t,D+0.03,T) for L,t,D,T in base])]:
    w=sleeves3(bars,Zc,Ls,specs,w0=0.3)
    scored(w,bars,start="2020-01-01",end="2024-01-01",tag=name)
