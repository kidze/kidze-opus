from lab import *
def devrep(w,label):
    net,turn=sim(w,end="2022-12-31"); st=stats(net,turn)
    print(label,'| Sh',gsh(net),'turn',st['turn_yr'],'calmar',st['calmar'],'cagr',st['cagr'],'sc',st['scale'],{y:v for y,v in pysharpe(net).items() if y<2023})
sets = {'3':[168,336,720],'5':[120,168,336,480,720],'7':[96,168,240,336,480,720,1080],'5b':[168,240,336,480,720],'4':[168,336,480,720],'long':[336,480,720,1080,1440],'short':[72,120,168,240,336]}
for k,L in sets.items():
    for reb in [24,48]:
        devrep(band_hold(ts_target(L),reb,0.0), f'ts{k} reb{reb}')
