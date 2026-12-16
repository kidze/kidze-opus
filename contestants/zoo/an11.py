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
Sb = S[:,[0]]  # btc short vote
Lb = L[:,[0]]
def run(label, gate_lo, gate_hi, k, longcut=0.0):
    gate=np.clip((Sb-gate_lo)/(gate_hi-gate_lo),0,1)
    P=(L*(1-longcut*gate) - k*S*gate)*LIST/nl*sc
    r=sim(P); d=stats(r,MD)
    print(report(r,label), "dev %.2f"%d[2], " 2x A %.2f B %.2f"%(stats(sim(P,0.002),MA)[2],stats(sim(P,0.002),MB)[2]))
P=(L-0.5*S)*LIST/nl*sc; print(report(sim(P),"ref k=.5"), "dev %.2f"%stats(sim(P),MD)[2])
P=(L)*LIST/nl*sc; print(report(sim(P),"ref k=0"), "dev %.2f"%stats(sim(P),MD)[2])
for lo,hi in ((0.3,0.7),(0.5,0.8),(0.4,0.6)):
    for k in (0.5,1.0):
        run(f"btcgate {lo}-{hi} k={k}",lo,hi,k)
run("gate .4-.6 k=1 longcut .5",0.4,0.6,1.0,0.5)
