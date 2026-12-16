from feats import *
P=pd.read_pickle("pred_H1.pkl")["lgb"]
z=P.div(P.abs().rolling(365,min_periods=60).mean().mean(axis=1),axis=0)
w_ml=(z.clip(0,2)*0.02/vol).clip(0,1)/6
def trend(lbs=(10,20,40,80,160)):
    ma=sum(np.sign(C/C.rolling(L).mean()-1) for L in lbs)/len(lbs)
    return (ma.clip(0)*0.5/(vol*np.sqrt(365))).clip(0,2)/6
w_tr=trend()
base=0.5*w_tr+0.5*w_ml.where(z.notna(),w_tr)
rows=[stats(sim(base),"base"),stats(sim(base,fee=0.002),"base 2x")]
for lbs in [(20,40,80),(5,10,20,40),(40,80,160,240),(10,20,40,80,160,240)]:
    w=0.5*trend(lbs)+0.5*w_ml.where(z.notna(),trend(lbs)); rows.append(stats(sim(w),f"lbs{lbs}"))
for L in [100,150,200]:
    up=bc(C["btc"]>C["btc"].rolling(L).mean()).astype(float)
    for lo in [0.0,0.5]:
        rows.append(stats(sim(base.mul(up+lo*(1-up))),f"btcMA{L} lo{lo}"))
pr=(base.shift(1)*R).sum(axis=1)
for n,tv in [(30,0.01),(60,0.01),(14,0.01)]:
    pv=pr.rolling(n,min_periods=10).std()
    k=(tv/pv).clip(0,2).fillna(1)
    k=k/k.loc["2020":].mean()
    rows.append(stats(sim(base.mul(k,axis=0)),f"pvt{n}"))
for sh in [0.3,0.7]:
    w=(1-sh)*w_tr+sh*w_ml.where(z.notna(),w_tr); rows.append(stats(sim(w),f"mlshare{sh}"))
show(rows)
