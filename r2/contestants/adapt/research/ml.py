import sys
from feats import *
import lightgbm as lgb
from sklearn.linear_model import Ridge
H=int(sys.argv[1]) if len(sys.argv)>1 else 1
names=list(F)
X=pd.concat({k:v.stack(future_stack=True) for k,v in F.items()},axis=1)
y=((C.shift(-H)/C-1)/(vol*np.sqrt(H))).stack(future_stack=True).clip(-3,3)
# label known only at t+H: train on rows with date <= refit_date - H days
dates=X.index.get_level_values(0)
refits=pd.date_range("2021-01-01","2025-12-01",freq="QS",tz="UTC")
pred={m:pd.Series(np.nan,index=X.index) for m in ["lgb","ridge"]}
for i,rd in enumerate(refits):
    tr=(dates < rd-pd.Timedelta(days=H)) 
    nxt=refits[i+1] if i+1<len(refits) else pd.Timestamp("2026-01-01",tz="UTC")
    te=(dates>=rd)&(dates<nxt)
    Xtr=X[tr]; ytr=y[tr]; ok=ytr.notna()&Xtr.notna().sum(axis=1).gt(len(names)*0.6)
    Xtr=Xtr[ok]; ytr=ytr[ok]
    m=lgb.LGBMRegressor(n_estimators=200,learning_rate=0.02,num_leaves=8,min_child_samples=200,subsample=0.7,subsample_freq=1,colsample_bytree=0.7,reg_lambda=10,n_jobs=2,deterministic=True,random_state=0,verbose=-1)
    m.fit(Xtr,ytr); pred["lgb"][te]=m.predict(X[te])
    r=Ridge(alpha=100).fit(Xtr.fillna(0),ytr); pred["ridge"][te]=r.predict(X[te].fillna(0))
    if i==len(refits)-1:
        print(sorted(zip(m.feature_importances_,names))[::-1][:12]); print(dict(zip(names,np.round(r.coef_,3))))
rows=[]
for k,p in pred.items():
    P=p.unstack()[C.columns]
    for y_ in range(2021,2026):
        a=P.loc[str(y_)].stack(); b=R.shift(-1).loc[str(y_)].stack(); j=pd.concat([a,b],axis=1).dropna()
        pass #,round(j[0].corr(j[1],method="spearman"),3))
    z=P.div(P.abs().rolling(365,min_periods=60).mean().mean(axis=1),axis=0)  # normalize
    for nm,sig in [("LS",z),("L",z.clip(0))]:
        w=(sig.clip(-2,2)*0.02/vol).clip(-1,1)/6
        if H>1: w=w.rolling(H).mean()
        rows.append(stats(sim(w,start="2021-01-01"),f"{k} H{H} {nm}"))
        rows.append(stats(sim(w,start="2021-01-01",fee=0.002),f"{k} H{H} {nm} 2x"))
show(rows)
pd.to_pickle({k:p.unstack()[C.columns] for k,p in pred.items()}, f"pred_H{H}.pkl")
