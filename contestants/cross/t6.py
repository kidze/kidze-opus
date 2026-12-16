from lab import *
z = sum(cs_z(zsig(lb, volnorm=False)) for lb in [168,336,720])/3
w = band_hold(norm_gross(z),12,0.0)
net,turn = sim(w)
print('ann vol', net.std()*np.sqrt(24*365), 'ann mean', net.mean()*24*365)
p=(1+net).cumprod(); dd=p/p.cummax()-1
print(dd.min(), dd.idxmin())
# monthly returns
m = (1+net).resample('ME').prod()-1
print((m*100).round(1).to_string())
