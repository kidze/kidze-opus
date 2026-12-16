from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
T1=pd.Timestamp('2022-12-31 23:59',tz='UTC')
cols=['ada','doge','xrp','sol']
rows=[]
for Lp in (1,2,3,4,6):
  z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[cols]
  for Ln in (4,8,12,16):
    nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
    for thr in (0.5,1.0,1.5,2.0):
      P=(-np.sign(z)*nxt*1e4).where(z.abs()>thr).loc[:T1]-20
      for E in (21,22,23,0,1,2,3):
        q=P[np.asarray(P.index.hour==E)]
        ys=[np.nanmean(q.loc[str(y)].values) for y in (2020,2021,2022)]
        rows.append((Lp,Ln,thr,E,min(ys),*ys, int(np.isfinite(q.values).sum())))
df=pd.DataFrame(rows,columns="Lp Ln thr E miny y20 y21 y22 n".split())
print(df.sort_values('miny',ascending=False).head(25).round(1).to_string(index=False))
sub=df[(df.Lp.isin([2,3]))&(df.Ln==12)&(df.thr==1.0)]
print(sub.round(1).to_string(index=False))
