from lab import *
for lb in [168,336,720,1080,1440,2160]:
    for reb in [24,72,168]:
        sig = np.log(C1).diff(lb)
        w = hold(xs_weights(sig), reb)
        net,turn = sim(w); g,_=sim(w,fee=0)
        st=stats(net,turn)
        print(lb,reb,'netSh',st['sharpe'],'grossSh',round(g.mean()/g.std()*np.sqrt(24*365),2),'turn',st['turn_yr'],'calmar',st['calmar'], pysharpe(net))
