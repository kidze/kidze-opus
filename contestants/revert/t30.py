from lib import *
from joint2 import joint2
bars=load_dev()
SL=((12,.06,36),(24,.08,48),(48,.09,48),(72,.10,48))
A=dict(start="2020-01-01",end="2024-01-01")
for g,c in [(2.4,0.9),(3.0,0.9),(3.0,1.2),(2.4,1.2),(3.6,1.2),(3.0,99),(2.0,0.9)]:
    w=joint2(bars,SL,gcap=g,ccap=c)
    s,res,m=scored(w,bars,tag=f"g{g} c{c}",**A)
    print("      max gross at scale",round(w.abs().sum(axis=1).max()*s,2), " per-coin", round(w.abs().max().max()*s,2))
    evalw(w.shift(1)*s,bars,tag="      late5",**A)
