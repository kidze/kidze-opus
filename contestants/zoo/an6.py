from lab import *
G = pickle.load(open("groups.pkl","rb"))
R = pd.read_pickle("groups_res.pkl")
r0 = R[R.k==0.0]
cand = r0[(r0.Acal>2.0)&(r0.y22>-0.45)&(r0.y20>0.5)].sort_values("Acal",ascending=False)
keys=[(a,b) for a,b in zip(cand.ind,cand.tf)]
print(keys)
d1 = bars.resample("1D")
vol = (np.log(d1.close).diff()).ewm(span=30,min_periods=20).std()*np.sqrt(365)
vv = vol.copy(); vv.index = vv.index + pd.Timedelta("23h")
vol1h = vv.reindex(IDX, method="ffill").to_numpy()
def ens(keys):
    return sum(G[x][0] for x in keys)/len(keys), sum(G[x][1] for x in keys)/len(keys)
def build(keys,k=0.5,tv=0.8,cap=3.0):
    L,S=ens(keys); P=pos_from(L,S,k); sc=np.clip(tv/np.where(np.isnan(vol1h),np.inf,vol1h),0,cap); return P*sc
def percoin(P,fee=0.001):
    Pp=np.vstack([np.zeros((1,6)),P[:-1]]); r=np.nan_to_num(RET)
    c=Pp*r
    out={}
    for nm,m in (("A",MA),("B",MB)):
        out[nm]={co:round(float(np.sum(c[m,j])),2) for j,co in enumerate(COINS)}
    return out
sets = {"all":keys, "1D":[x for x in keys if x[1]=="1D"], "4h+1D":[x for x in keys if x[1]!="1h"], "4h":[x for x in keys if x[1]=="4h"]}
for nm,ks in sets.items():
    for k in (0.25,0.5):
        P=build(ks,k)
        print(report(sim(P),f"{nm}({len(ks)}) k={k}"), "| 2xfee B cal %.2f A cal %.2f"%(stats(sim(P,0.002),MB)[2],stats(sim(P,0.002),MA)[2]))
P=build(keys,0.5)
print(percoin(P))
# btc only / drop-one-coin robustness
for j,co in enumerate(COINS):
    P2=P.copy(); P2[:,j]=0
    print("drop",co,report(sim(P2),""))
# group leave-one-out spread
vals=[]
for x in keys:
    ks=[y for y in keys if y!=x]; r=sim(build(ks,0.5)); vals.append((stats(r,MA)[2],stats(r,MB)[2]))
print("LOO A cal range",min(v[0] for v in vals),max(v[0] for v in vals),"B",min(v[1] for v in vals),max(v[1] for v in vals))
# time-shift: lag signals by 1 htf? emulate 1h-late fill
