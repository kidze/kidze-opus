from lib import *
from joint import joint_weights
bars=load_dev()
SL=((12,.06,36),(24,.08,48),(48,.09,48),(72,.10,48))
for g,c in [(99,99),(1.2,99),(0.9,99),(0.6,99),(99,0.6),(99,0.3),(1.2,0.6),(0.9,0.6),(0.9,0.3)]:
    w=joint_weights(bars,SL,gcap=g,ccap=c)
    scored(w,bars,start="2020-01-01",end="2024-01-01",tag=f"gcap{g} ccap{c}")
