from lib import *
import strategy_primary as sp
bars=load_dev()
w=sp.make_weights(bars)
s=0.212
for d in [0,1,2,3,4,6,9,12]:
    evalw(w.shift(d)*s,bars,start="2020-01-01",end="2024-01-01",tag=f"delay {d*5}min")
wb=(w+w.shift(3))/2
evalw(wb*s,bars,start="2020-01-01",end="2024-01-01",tag="blend 0/15")
wb=(w+w.shift(2)+w.shift(6))/3
evalw(wb*s,bars,start="2020-01-01",end="2024-01-01",tag="blend 0/10/30")
