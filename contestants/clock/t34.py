from h import *
import warnings; warnings.filterwarnings("ignore")
cols=['ada','doge','xrp','sol']
rows=[]
for Lp in (4,8,12,24):
  r=LR.rolling(Lp).sum()[cols]
  for Ln in (4,8,12):
    nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
    for A in (0.03,0.05):
      Ax=A*np.sqrt(Lp/12)
      g=(np.sign(r)*nxt*1e4).where(r.abs()>Ax)
      for E in range(24):
        q=g[np.asarray(g.index.hour==E)]
        ys=[np.nanmean(q.loc[str(y)].values) for y in (2020,2021,2022)]
        rows.append((Lp,Ln,A,E,*ys))
df=pd.DataFrame(rows,columns="Lp Ln A E y20 y21 y22".split())
df['miny_mom']=df[['y20','y21','y22']].min(axis=1)-20
df['miny_rev']=(-df[['y20','y21','y22']]).min(axis=1)-20
sel=df[~df.E.between(15,23)]
print("momentum outside 15-23"); print(sel.sort_values('miny_mom',ascending=False).head(12).round(0).to_string(index=False))
print("reversal"); print(df.sort_values('miny_rev',ascending=False).head(12).round(0).to_string(index=False))
