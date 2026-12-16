from feats import *
Pd=pd.read_pickle("preds_abc.pkl")
def nz(P): return P.div(P.abs().rolling(365,min_periods=60).mean().mean(axis=1),axis=0)
ma=sum(np.sign(C/C.rolling(L).mean()-1) for L in (10,20,40,80,160))/5
W={"tr":(ma.clip(0)*0.5/(vol*np.sqrt(365))).clip(0,2)/6}
for k,P in Pd.items():
    z=nz(P); W[k]=((z.clip(0,2)*0.02/vol).clip(0,1)/6).where(z.notna())
def pvt(w):
    pr=(w.shift(1)*R).sum(axis=1); k=(0.01/pr.rolling(30,min_periods=10).std()).clip(0,2).fillna(1); return w.mul(k,axis=0)
# sleeve returns (gross of fees, proxy)
SR={k:(w.shift(1)*R).sum(axis=1) for k,w in W.items()}
SR=pd.DataFrame(SR)
rows=[]
def combine(wts):  # wts: DataFrame date x sleeve
    out=0
    for k in W:
        wk=W[k].fillna(W["tr"]) if k!="tr" else W[k]
        out=out+wk.mul(wts[k],axis=0)
    return out
eq=pd.DataFrame(1/4,index=C.index,columns=list(W))
rows.append(stats(sim(pvt(combine(eq))),"equal4"))
qs=pd.date_range("2020-01-01","2026-01-01",freq="QS",tz="UTC")
for look in [182,365,730]:
  for temp in ["pos","rank"]:
    m=pd.DataFrame(np.nan,index=C.index,columns=list(W))
    for q in qs:
        hist=SR.loc[:q-pd.Timedelta(days=1)].iloc[-look:]
        sh=hist.mean()/hist.std()
        sh=sh.fillna(0)
        if temp=="pos": v=sh.clip(lower=0)+0.1
        else: v=sh.rank()
        m.loc[q]=(v/v.sum()).values if q in m.index else None
    m=m.ffill().fillna(0.25)
    rows.append(stats(sim(pvt(combine(m))),f"meta {look} {temp}"))
    if look==365 and temp=="pos": print(m.resample("QS").first().round(2).loc["2021":].to_string())
show(rows)
