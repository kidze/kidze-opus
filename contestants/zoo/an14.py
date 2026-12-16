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
for p in (0.7,1.0,1.5,2.0,3.0):
    for k in (0.5,):
        P=(L**p - k*S**p)*LIST/nl*sc
        r=sim(P); print(report(r,f"p={p} k={k}"),"dev %.2f"%stats(r,MD)[2],"turn %.0f"%(np.abs(np.diff(P,axis=0)).sum()/(len(P)/24/365.25)/np.abs(P).sum(axis=1).mean()))
# vol span/cap variants
for span in (14,30,60,90):
    vol = (np.log(d1.close).diff()).ewm(span=span,min_periods=20).std()*np.sqrt(365)
    vv = vol.copy(); vv.index = vv.index + pd.Timedelta("23h")
    v1 = vv.reindex(IDX, method="ffill").to_numpy()
    for cap in (1.5,3.0):
        s2=np.clip(0.8/np.where(np.isnan(v1),np.inf,v1),0,cap)
        P=(L-0.5*S)*LIST/nl*s2; r=sim(P); print(report(r,f"span={span} cap={cap}"),"dev %.2f"%stats(r,MD)[2])
# no vol scaling at all (equal weight)
P=(L-0.5*S)*LIST/nl; r=sim(P); print(report(r,"no volscale"),"dev %.2f"%stats(r,MD)[2])
