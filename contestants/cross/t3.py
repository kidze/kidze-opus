from lab import *
# gross sharpe of short horizons, reversal sign
for lb in [1,2,4,8,12,24,48,72]:
    for reb in [1,4,24]:
        sig = np.log(C1).diff(lb)
        w = hold(xs_weights(sig), reb)
        g,_=sim(w,fee=0); n,t=sim(w)
        print(lb,reb,'grossSh(mom)',round(g.mean()/g.std()*np.sqrt(24*365),2),'turn',round(t.sum()/4,0), 'bps/turn', round(g.mean()*len(g)/ (t.sum())*1e4,1), pysharpe(g))
