from lab import *
LB=[168,240,336,480,720,1080]
sl={}
for lb in LB:
    w = band_hold(ts_target([lb]),48,0.0)
    n,_ = sim(w,start="2019-06-01"); sl[lb]=(w,n)
def comb(win, mode):
    ns = pd.DataFrame({lb:sl[lb][1] for lb in LB})
    perf = ns.rolling(win).mean()/ns.rolling(win).std()
    perf = perf.shift(1)
    if mode=='pos':
        a = perf.clip(lower=0)
    elif mode=='rank':
        a = perf.rank(axis=1)
    a = a.div(a.sum(axis=1).replace(0,np.nan),axis=0).fillna(1/len(LB))
    # update daily
    hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
    a = a[(hrs%24)==23].reindex(C1.index).ffill().fillna(1/len(LB))
    w = sum(sl[lb][0].mul(a[lb],axis=0) for lb in LB)
    return w
w_eq = sum(sl[lb][0] for lb in LB)/len(LB)
net,turn=sim(w_eq); print('equal', stats(net,turn), pysharpe(net))
for win in [24*60,24*120,24*240]:
    for mode in ['pos','rank']:
        w = comb(win,mode); net,turn=sim(w); st=stats(net,turn); print(win//24,mode,st['calmar'],st['turn_yr'],pysharpe(net))
