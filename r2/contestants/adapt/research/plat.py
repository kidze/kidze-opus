import sys
from feats import *
import lightgbm as lgb
names=list(F)
X=pd.concat({k:v.stack(future_stack=True) for k,v in F.items()},axis=1)
y=((C.shift(-1)/C-1)/vol).stack(future_stack=True).clip(-3,3)
dates=X.index.get_level_values(0)
def run(nl=8,ne=200,lr=0.02,mcs=200,freq="QS",drop=()):
    cols=[c for c in names if c not in drop]
    refits=pd.date_range("2021-01-01","2025-12-01",freq=freq,tz="UTC")
    pred=pd.Series(np.nan,index=X.index)
    for i,rd in enumerate(refits):
        tr=dates<rd-pd.Timedelta(days=1); nxt=refits[i+1] if i+1<len(refits) else pd.Timestamp("2026-01-01",tz="UTC")
        te=(dates>=rd)&(dates<nxt)
        Xtr=X.loc[tr,cols]; ytr=y[tr]; ok=ytr.notna()&Xtr.notna().sum(axis=1).gt(len(cols)*0.6)
        m=lgb.LGBMRegressor(n_estimators=ne,learning_rate=lr,num_leaves=nl,min_child_samples=mcs,subsample=0.7,subsample_freq=1,colsample_bytree=0.7,reg_lambda=10,n_jobs=2,deterministic=True,force_row_wise=True,random_state=0,verbose=-1)
        m.fit(Xtr[ok],ytr[ok]); pred[te]=m.predict(X.loc[te,cols])
    return pred.unstack()[C.columns]
ma=sum(np.sign(C/C.rolling(L).mean()-1) for L in (10,20,40,80,160))/5
w_tr=(ma.clip(0)*0.5/(vol*np.sqrt(365))).clip(0,2)/6
def evalP(P,lab):
    z=P.div(P.abs().rolling(365,min_periods=60).mean().mean(axis=1),axis=0)
    w_ml=(z.clip(0,2)*0.02/vol).clip(0,1)/6
    w=0.5*w_tr+0.5*w_ml.where(z.notna(),w_tr)
    pr=(w.shift(1)*R).sum(axis=1); k=(0.01/pr.rolling(30,min_periods=10).std()).clip(0,2).fillna(1)
    w=w.mul(k,axis=0)
    return [stats(sim(w),lab), stats(sim(w_ml.mul(k,axis=0)).loc["2021":],lab+" MLonly")]
rows=[]
rows+=evalP(run(),"base")
rows+=evalP(run(nl=4),"nl4")
rows+=evalP(run(nl=16),"nl16")
rows+=evalP(run(ne=100),"ne100")
rows+=evalP(run(ne=400),"ne400")
rows+=evalP(run(freq="MS"),"monthly")
rows+=evalP(run(freq="YS"),"yearly")
rows+=evalP(run(drop=("fng","fngch","vix","vixch","spx20","stab30","mvrv","cbp","cbp7","usd20")),"no-ext")
rows+=evalP(run(drop=("fr","fr7","frx")),"no-fund")
show(rows)
