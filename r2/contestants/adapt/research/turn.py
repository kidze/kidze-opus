from feats import *
P=pd.read_pickle("pred_H1.pkl")["lgb"]
z=P.div(P.abs().rolling(365,min_periods=60).mean().mean(axis=1),axis=0)
def mk(lbs=(10,20,40,80,160),span=1,step=1/120,ema_ml=1,tv=0.01,pd_=30,mlneg=0.0):
    ma=sum(np.sign(C/C.rolling(L).mean()-1) for L in lbs)/len(lbs)
    w_tr=(ma.clip(0)*0.5/(vol*np.sqrt(365))).clip(0,2)/6
    zz=z.ewm(span=ema_ml).mean() if ema_ml>1 else z
    w_ml=(zz.clip(-mlneg*2,2)*0.02/vol).clip(-1,1)/6
    w=0.5*w_tr+0.5*w_ml.where(zz.notna(),w_tr)
    pr=(w.shift(1)*R).sum(axis=1); k=(tv/pr.rolling(pd_,min_periods=10).std()).clip(0,2).fillna(1)
    w=w.mul(k,axis=0)
    if span>1: w=w.ewm(span=span).mean()
    return (w/step).round()*step
rows=[]
for kw in [{},dict(step=1/60),dict(step=1/30),dict(span=3),dict(ema_ml=3),dict(ema_ml=5),dict(pd_=45),dict(pd_=60),dict(lbs=(5,10,20,40,80)),dict(mlneg=0.5),dict(mlneg=1.0)]:
    w=mk(**kw); r1=sim(w); r2=sim(w,fee=0.002)
    a=stats(r1,str(kw)); b=stats(r2,"")
    a["cal2x"]=b["cal"]; a["turn/yr"]=round(float((w.diff().abs().sum(axis=1)).loc["2020":].sum()/6),1); rows.append(a)
show(rows)
