from lab import *
vol_h = H1.volume*H1.close   # dollar volume proxy per hour (quote units)
def rep(sig, label, reb=12, thr=0.0, sign=1):
    z = cs_z(sig)
    w = band_hold(norm_gross(z*sign), reb, thr)
    net,turn = sim(w); g,_=sim(w,fee=0); st=stats(net,turn)
    print(label,'sign',sign,'| net',gsh(net),'gross',gsh(g),'turn',st['turn_yr'],'calmar',st['calmar'], pysharpe(net))
facs = {}
for win in [168,720]:
    facs[f'rvol{win}'] = R1.rolling(win, min_periods=win//2).std()
    facs[f'max{win}'] = R1.rolling(win, min_periods=win//2).max()
    facs[f'min{win}'] = R1.rolling(win, min_periods=win//2).min()
    facs[f'skew{win}'] = R1.rolling(win, min_periods=win//2).skew()
    facs[f'dvol{win}'] = np.log(vol_h.rolling(win, min_periods=win//2).mean())
    facs[f'dvolchg{win}'] = np.log(vol_h.rolling(win//4, min_periods=win//8).mean()/vol_h.rolling(win, min_periods=win//2).mean())
    facs[f'rng{win}'] = ((H1.high-H1.low)/H1.close).rolling(win, min_periods=win//2).mean()
    facs[f'amihud{win}'] = (R1.abs()/vol_h).rolling(win, min_periods=win//2).mean()
facs['ltrev2160'] = LR.diff(2160)
facs['ltrev4320'] = LR.diff(4320)
for k,v in facs.items():
    for s in [1,-1]:
        rep(v, k, sign=s)
