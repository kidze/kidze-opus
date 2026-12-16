from lib import *
import itertools
bars=load_dev()
Ls=(6,12,24,48,72)
Zc = zscores2(bars,Ls)
for Tset in [(24,36,36),(36,48,48),(48,72,72),(72,96,96),(96,144,144),(12,18,18)]:
    specs=[(12,4,.06,Tset[0]),(24,4,.08,Tset[1]),(48,4,.09,Tset[2])]
    w=sleeves3(bars,Zc,Ls,specs)
    scored(w,bars,tag=f"T{Tset}")
for specs,nm in [([(6,4.5,.05,12),(12,4,.06,24),(24,4,.08,36),(48,4,.09,36),(72,3.5,.10,36)],"5sleeve"),
                 ([(12,4,.06,36),(24,4,.08,48),(48,4,.09,48),(72,3.5,.10,48)],"4sleeve")]:
    w=sleeves3(bars,Zc,Ls,specs,w0=0.3)
    scored(w,bars,tag=nm)
