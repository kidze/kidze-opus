from lab import *
import itertools
def run(lbs, volnorm, reb, thr, label=""):
    z = sum(cs_z(zsig(lb, volnorm=volnorm)) for lb in lbs)/len(lbs)
    # coins with NaN signal: sum gives NaN if any nan -> fine (needs all lbs)
    tgt = norm_gross(z)
    w = band_hold(tgt, reb, thr)
    net,turn = sim(w); g,_=sim(w,fee=0)
    st = stats(net,turn)
    print(label, lbs, 'vn',volnorm,'reb',reb,'thr',thr,'| net',gsh(net),'gross',gsh(g),'turn',st['turn_yr'],'calmar',st['calmar'],'cagr',st['cagr'],'sc',st['scale'], pysharpe(net))
for lbs in [[336],[72],[48,72,168,336,720],[168,336,720],[72,168,336],[336,720]]:
    for vn in [False, True]:
        for reb,thr in [(4,0.0),(12,0.0),(12,0.25),(24,0.3)]:
            run(lbs, vn, reb, thr)
