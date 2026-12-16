from lab import *
G = pickle.load(open("groups.pkl","rb"))
import zoocore
keys=zoocore.MEMBERS_ALL
R = pd.read_pickle("groups_res.pkl"); r0=R[R.k==0.0]
rest=[(a,b) for a,b in zip(r0.ind,r0.tf) if (a,b) not in keys and b!="1h"]
trendrest=[x for x in rest if Z.REG[x[0]][3] in ("trend","flow")]
print(len(keys),len(rest),len(trendrest))
d1 = bars.resample("1D")
vol = (np.log(d1.close).diff()).ewm(span=30,min_periods=20).std()*np.sqrt(365)
vv = vol.copy(); vv.index = vv.index + pd.Timedelta("23h")
vol1h = vv.reindex(IDX, method="ffill").to_numpy()
sc=np.clip(0.8/np.where(np.isnan(vol1h),np.inf,vol1h),0,3.0)
def P_of(ks,k=0.5):
    L=sum(G[x][0] for x in ks)/len(ks); S=sum(G[x][1] for x in ks)/len(ks)
    return pos_from(L,S,k)*sc
for nm,ks in (("selected",keys),("rest-all",rest),("rest-trend/flow",trendrest)):
    for k in (0.0,0.5):
        print(report(sim(P_of(ks,k)),f"{nm} k={k}"))
print(trendrest)
# random subsets of 37 from all non-1h groups: distribution of B calmar
allg=[x for x in G if x[1]!="1h"]
rng=np.random.default_rng(0); Bc=[];Ac=[]
for i in range(30):
    ks=[allg[j] for j in rng.choice(len(allg),37,replace=False)]
    r=sim(P_of(ks,0.5)); Ac.append(stats(r,MA)[2]); Bc.append(stats(r,MB)[2])
print("random37 A cal mean %.2f sd %.2f ; B cal mean %.2f sd %.2f"%(np.mean(Ac),np.std(Ac),np.mean(Bc),np.std(Bc)))
