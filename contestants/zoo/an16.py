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
for nm,cols in (("btc",[0]),("eth",[1]),("btc+eth",[0,1]),("sol",[2]),("xrp",[3]),("ada",[4]),("doge",[5]),("alts(sol xrp ada doge)",[2,3,4,5])):
    mask=np.zeros(6); mask[cols]=1
    P=(L-0.5*S)*LIST*mask/mask.sum()*sc
    r=sim(P); print(report(r,nm), "dev %.2f"%stats(r,MD)[2])
