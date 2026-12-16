from lab import *
print(C1.index[:3], C1.iloc[-3:])
# check shift alignment: C1 index t = hour open t, close at t+1h. w[t] decided at t+1h. earns C1[t+1]/C1[t]-1  => shift(-1)
for lb in [1,4,12,24,72,168,336,720]:
    for reb in [24]:
        sig = np.log(C1).diff(lb)
        w = xs_weights(sig)
        # hold weights: only update every `reb` hours
        mask = (C1.index.hour % reb == reb-1)
        w = w[np.asarray(mask)].reindex(w.index).ffill()
        for sgn,nm in [(1,'mom'),(-1,'rev')]:
            net,turn = sim(w*sgn)
            print(lb,reb,nm, stats(net,turn))
