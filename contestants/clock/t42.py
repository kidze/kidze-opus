from h import *
import warnings; warnings.filterwarnings("ignore")
cols=['ada','doge','xrp','sol']
rows=[]
for Lp in (4,6,8,12):
  r=LR.rolling(Lp).sum()[cols]
  for Ln in (2,4,6,8):
    nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
    for A in (0.02,0.03,0.04):
      Ax=A*np.sqrt(Lp/12)
      g=(-np.sign(r)*nxt*1e4).where(r.abs()>Ax)
      for E in range(24):
        q=g[np.asarray(g.index.hour==E)]
        ys=[np.nanmean(q.loc[str(y)].values)-20 for y in (2020,2021,2022)]
        n=int(np.isfinite(q.loc['2020':'2022'].values).sum())
        rows.append((Lp,Ln,A,E,*ys,n))
df=pd.DataFrame(rows,columns="Lp Ln A E y20 y21 y22 n".split())
df['miny']=df[['y20','y21','y22']].min(axis=1)
print(df.sort_values('miny',ascending=False).head(25).round(1).to_string(index=False))
