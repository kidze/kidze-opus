from lab import *
G = pickle.load(open("groups.pkl","rb"))
R = pd.read_pickle("groups_res.pkl")
r0 = R[R.k==0.0]
cand = r0[(r0.Acal>2.0)&(r0.y22>-0.45)&(r0.y20>0.5)].sort_values("Acal",ascending=False)
keys=[(a,b) for a,b in zip(cand.ind,cand.tf)]
def ens(keys,k=0.0):
    L=sum(G[x][0] for x in keys)/len(keys); S=sum(G[x][1] for x in keys)/len(keys)
    return L,S
L,S=ens(keys)
# daily vol per coin on 1h grid
d1 = bars.resample("1D")
lr = np.log(d1.close).diff()
vol = lr.ewm(span=30,min_periods=20).std()*np.sqrt(365)
vol1h = pd.DataFrame(d1.to_5m if False else 0, index=IDX, columns=COINS)
vv = vol.copy(); vv.index = vv.index + pd.Timedelta("23h")
vol1h = vv.reindex(IDX, method="ffill").to_numpy()
def volscale(P, tv=0.6, cap=2.0):
    sc = np.clip(tv/np.where(np.isnan(vol1h),np.inf,vol1h),0,cap)
    return P*sc
for k in (0.0,0.25,0.5):
    base = pos_from(L,S,k)
    print(report(sim(base),f"k={k} base"))
    for tv in (0.4,0.6,0.8,1.2):
        print(report(sim(volscale(base,tv,3.0)),f"k={k} invvol tv={tv}"))
# portfolio-level vol target
def portvol(P, tv=0.5, win=30*24, cap=3.0):
    r = sim(P, fee=0.0)
    s = pd.Series(r).rolling(win, min_periods=24*10).std().to_numpy()*np.sqrt(24*365)
    sc = np.clip(tv/np.where(np.isnan(s)|(s==0),np.inf,s),0,cap)
    sc = np.concatenate([[1],sc[:-1]]) if False else sc
    return P*sc[:,None]
base=pos_from(L,S,0.25)
for tv in (0.3,0.5,0.7):
    print(report(sim(portvol(base,tv)),f"k=.25 portvol tv={tv}"))
