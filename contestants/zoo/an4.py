from lab import *
G = pickle.load(open("groups.pkl","rb"))
R = pd.read_pickle("groups_res.pkl")
r0 = R[R.k==0.0]
cand = r0[(r0.Acal>2.0)&(r0.y22>-0.45)&(r0.y20>0.5)].sort_values("Acal",ascending=False)
print(len(cand))
keys=[(a,b) for a,b in zip(cand.ind,cand.tf)]
def ens(keys,k=0.0):
    L=sum(G[x][0] for x in keys)/len(keys); S=sum(G[x][1] for x in keys)/len(keys)
    return pos_from(L,S,k)
for k in (0.0,0.25,0.5,1.0):
    r=sim(ens(keys,k)); print(report(r,f"all{len(keys)} k={k}"))
# by tf
for tf in ("1D","4h","1h"):
    kk=[x for x in keys if x[1]==tf]
    if kk: print(report(sim(ens(kk)),f"{tf} n={len(kk)}"))
# greedy forward on A calmar
pool=keys; chosen=[]; best=-9
for it in range(12):
    bs=None
    for x in pool:
        if x in chosen: continue
        a=stats(sim(ens(chosen+[x])),MA)[2]
        if bs is None or a>bs[0]: bs=(a,x)
    chosen.append(bs[1]); print(it,bs[1],round(bs[0],2), report(sim(ens(chosen)),"greedy"))
