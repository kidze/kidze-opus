from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
alts=['ada','doge','xrp','sol']
T1=pd.Timestamp('2022-12-31 23:59',tz='UTC')
res=[]
for Lp in (1,2,3,4,6,8,12,24,48):
  z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[alts]
  for Ln in (2,3,4,6,8,12,16,24):
    nxt=LR.rolling(Ln).sum().shift(-Ln)[alts]
    pn=(np.sign(z)*nxt*1e4)
    for sgn,name in ((1,'mom'),(-1,'rev')):
      for thr in (1.0,):
        P=(sgn*pn).where(z.abs()>thr).loc[:T1]
        for E in range(24):
            q=P[np.asarray(P.index.hour==E)]
            ys=[np.nanmean(q.loc[str(y)].values)-20 for y in (2020,2021,2022)]
            res.append((name,Lp,Ln,E,min(ys),np.mean(ys),*ys))
df=pd.DataFrame(res,columns="dir Lp Ln E miny mean y20 y21 y22".split())
print(df.sort_values('miny',ascending=False).head(40).round(1).to_string(index=False))
print((df.miny>10).groupby(df.dir).sum())
print(df[(df.dir=='rev')&(df.miny>10)].sort_values('miny',ascending=False).round(1).to_string(index=False))
print(df[(df.dir=='mom')&(df.miny>10)&(~df.E.between(14,22))].sort_values('miny',ascending=False).round(1).to_string(index=False))
