from lab import *
tg = ts_target([168,336,720])
for reb in [24,72]:
    res=[]
    for ph in range(0,reb,max(1,reb//8)):
        w = band_hold_ph(tg, reb, 0.0, ph)
        net,turn=sim(w); st=stats(net,turn)
        res.append((ph,gsh(net),st['calmar']))
    print(reb,res)
