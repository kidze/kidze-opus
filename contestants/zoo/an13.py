from lab import *
from lab import _slice
G = pickle.load(open("groups.pkl","rb"))
d1 = bars.resample("1D")
vol = (np.log(d1.close).diff()).ewm(span=30,min_periods=20).std()*np.sqrt(365)
vv = vol.copy(); vv.index = vv.index + pd.Timedelta("23h")
vol1h = vv.reindex(IDX, method="ffill").to_numpy()
sc=np.clip(0.8/np.where(np.isnan(vol1h),np.inf,vol1h),0,3.0)
def P_of(ks,k=0.5):
    L=sum(G[x][0] for x in ks)/len(ks); S=sum(G[x][1] for x in ks)/len(ks)
    return pos_from(L,S,k)*sc
M1 = _slice("2020-01-01","2022-01-01")
# select on 2020-2021 only: long-only group calmar>2 , 2020 y>0.5 , not 1h
rows=[]
for (n,tf),(L,S) in G.items():
    if tf=="1h": continue
    r=sim(pos_from(L,S,0.0)*sc); a=stats(r,M1); y20=np.prod(1+r[YR[2020]])-1
    rows.append((n,tf,a[2],a[0],y20))
T=pd.DataFrame(rows,columns=["ind","tf","cal","cagr","y20"])
sel=[(a,b) for a,b,c,d,e in rows if c>2.0 and e>0.5]
print(len(sel))
for k in (0.0,0.25,0.5):
    P=P_of(sel,k); r=sim(P)
    print(report(r,f"WF sel(2020-21) n={len(sel)} k={k}"), "2022 cal %.2f"%stats(r,YR[2022])[2], "2022 only:%+.0f%% dd %.0f%%"%(100*(np.prod(1+r[YR[2022]])-1),100*stats(r,YR[2022])[1]))
# random-baseline: avg of all non-1h groups
allg=[x for x in G if x[1]!="1h"]
for k in (0.0,0.5):
    r=sim(P_of(allg,k)); print(report(r,f"ALL {len(allg)} groups k={k}"))
