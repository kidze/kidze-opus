from lib import *
import strategy_primary as sp
bars=load_dev()
lc=np.log(bars.close); r5=lc.diff(); sig=r5.rolling(2016,min_periods=1008).std()
# first-trigger events of the 24-bar sleeve for alts; mean cumulative log return k bars after trigger
L,D,T=24,0.08,48
r=lc.diff(L); z=r/(sig*np.sqrt(L))
rows=[]
for c in sp.COINS:
    zc=z[c].to_numpy(); rc=r[c].to_numpy(); l=lc[c].to_numpy(); last=-10**9
    for t in np.flatnonzero((zc<-4)&(rc<=-D)&bars.valid[c].to_numpy()):
        if t-last<48 or t+288>=len(l) or t>=len(l)-300: continue
        last=t
        rows.append([ (l[t+k]-l[t])*1e4 for k in (3,6,12,24,36,48,72,144,288)]+[bars.index[t].year])
a=np.array(rows)
print("n events",len(a))
print("mean cum return bp at +15m,30m,1h,2h,3h,4h,6h,12h,24h:",a[:,:-1].mean(axis=0).round(0))
print("median:",np.median(a[:,:-1],axis=0).round(0))
