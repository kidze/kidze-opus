from lab import *
G = pickle.load(open("groups.pkl","rb"))
import zoocore
keys=zoocore.MEMBERS_ALL
L=sum(G[x][0] for x in keys)/len(keys); S=sum(G[x][1] for x in keys)/len(keys)
d1 = bars.resample("1D")
vol = (np.log(d1.close).diff()).ewm(span=30,min_periods=20).std()*np.sqrt(365)
vv = vol.copy(); vv.index = vv.index + pd.Timedelta("23h")
vol1h = vv.reindex(IDX, method="ffill").to_numpy()
sc=np.clip(0.8/np.where(np.isnan(vol1h),np.inf,vol1h),0,3.0)
nl = LIST.sum(axis=1, keepdims=True).clip(min=1)
for s0 in (0.0,0.4,0.6,0.8):
    for k in (0.5,1.0):
        Se=np.maximum(S-s0,0)/(1-s0)
        P=(L-k*Se)*LIST/nl*sc
        r=sim(P); print(report(r,f"s0={s0} k={k}"), " 2x A %.2f B %.2f"%(stats(sim(P,0.002),MA)[2],stats(sim(P,0.002),MB)[2]))
