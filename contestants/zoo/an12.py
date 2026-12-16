from lab import *
G = pickle.load(open("groups.pkl","rb"))
import zoocore
d1 = bars.resample("1D")
vol = (np.log(d1.close).diff()).ewm(span=30,min_periods=20).std()*np.sqrt(365)
vv = vol.copy(); vv.index = vv.index + pd.Timedelta("23h")
vol1h = vv.reindex(IDX, method="ffill").to_numpy()
sc=np.clip(0.8/np.where(np.isnan(vol1h),np.inf,vol1h),0,3.0)
def P_of(ks,k=0.5):
    L=sum(G[x][0] for x in ks)/len(ks); S=sum(G[x][1] for x in ks)/len(ks)
    return pos_from(L,S,k)*sc
BRK=[(i,t) for i in ("ichimoku","keltner","bb_brk","donchian","supertrend","chandelier","squeeze") for t in ("4h","1D")]
top8=[('ichimoku','1D'),('keltner','4h'),('keltner','1D'),('bb_brk','1D'),('sma_filter','4h'),('wavetrend','1D'),('aroon','1D'),('ichimoku','4h')]
sets={"breakout14":BRK,"top8":top8,"1D only":[x for x in zoocore.MEMBERS_ALL if x[1]=="1D"],"4h only":[x for x in zoocore.MEMBERS_ALL if x[1]=="4h"],"all37":zoocore.MEMBERS_ALL}
for nm,ks in sets.items():
    for k in (0.0,0.25,0.5):
        P=P_of(ks,k); r=sim(P)
        print(report(r,f"{nm} k={k}"),"dev %.2f"%stats(r,MD)[2],"2x dev %.2f"%stats(sim(P,0.002),MD)[2])
