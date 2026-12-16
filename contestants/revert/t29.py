from lib import *
from joint2 import joint2
bars=load_dev()
SL=((12,.06,36),(24,.08,48),(48,.09,48),(72,.10,48))
A=dict(start="2020-01-01",end="2024-01-01")
for g,c in [(99,99),(2.4,99),(1.8,99),(1.2,99),(0.9,99),(1.8,0.9),(1.2,0.6),(99,0.6),(99,0.9)]:
    w=joint2(bars,SL,gcap=g,ccap=c)
    s,res,m=scored(w,bars,tag=f"g{g} c{c}",**A)
    print("      max raw gross",round(w.abs().sum(axis=1).max(),2),"-> at scale",round(w.abs().sum(axis=1).max()*s,2), " max per-coin at scale", round(w.abs().max().max()*s,2))
