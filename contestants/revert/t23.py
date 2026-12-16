from lib import *
from joint import joint_weights
bars=load_dev()
SL=((12,.06,36),(24,.08,48),(48,.09,48),(72,.10,48))
for lock_ret,lb in [(0,0),(0.03,288),(0.05,288),(0.05,864),(0.08,288),(0.03,72),(0.05,144)]:
    w=joint_weights(bars,SL,lock_ret=lock_ret,lock_bars=lb)
    scored(w,bars,start="2020-01-01",end="2024-01-01",tag=f"lock ret>={lock_ret} bars={lb}")
