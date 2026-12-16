from lab import *
from numba import njit
G = pickle.load(open("groups.pkl","rb"))
R = pd.read_pickle("groups_res.pkl")
r0 = R[R.k==0.0]
cand = r0[(r0.Acal>2.0)&(r0.y22>-0.45)&(r0.y20>0.5)].sort_values("Acal",ascending=False)
keys=[(a,b) for a,b in zip(cand.ind,cand.tf) if a!="x" and b!="1h"]
d1 = bars.resample("1D")
def volpath(span=30):
    vol = (np.log(d1.close).diff()).ewm(span=span,min_periods=20).std()*np.sqrt(365)
    vv = vol.copy(); vv.index = vv.index + pd.Timedelta("23h")
    return vv.reindex(IDX, method="ffill").to_numpy()
@njit
def band(P, thr):
    out=np.zeros_like(P)
    for j in range(P.shape[1]):
        cur=0.0
        for i in range(P.shape[0]):
            if abs(P[i,j]-cur)>thr or (P[i,j]==0.0 and cur!=0.0 and abs(cur)<2*thr):
                cur=P[i,j]
            out[i,j]=cur
    return out
L=sum(G[x][0] for x in keys)/len(keys); S=sum(G[x][1] for x in keys)/len(keys)
vol1h=volpath(30)
def turn(P):
    return np.abs(np.diff(P,axis=0)).sum()/ (len(P)/24/365.25) / (np.abs(P).sum(axis=1).mean())
def build(k=0.5,tv=0.8,cap=3.0,thr=0.0, vol=vol1h):
    P=pos_from(L,S,k)*np.clip(tv/np.where(np.isnan(vol),np.inf,vol),0,cap)
    return band(P,thr) if thr>0 else P
for thr in (0,0.02,0.05,0.1,0.15):
    P=build(thr=thr)
    print(thr, "turn/yr/gross %.1f"%turn(P), report(sim(P),""), "2x: A %.2f B %.2f"%(stats(sim(P,0.002),MA)[2],stats(sim(P,0.002),MB)[2]))
