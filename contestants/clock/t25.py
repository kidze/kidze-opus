from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
def stat(cols,Lp,Ln,thr,Es):
  z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[cols]; nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
  P=(-np.sign(z)*nxt*1e4).where(z.abs()>thr)
  m=np.asarray(P.index.hour.isin(Es)); q=P[m]
  return [round(np.nanmean(q.loc[str(y)].values)-20,0) for y in (2019,2020,2021,2022)], int(np.isfinite(q.loc[:'2022'].values).sum())
allc=list(COINS)
for Lp in (2,3):
  for Ln in (8,12,16):
    for thr in (0.75,1.0,1.5):
      print(Lp,Ln,thr,"all6 E{23,0}",stat(allc,Lp,Ln,thr,[23,0]),"btceth",stat(['btc','eth'],Lp,Ln,thr,[23,0]),"E0 only all6",stat(allc,Lp,Ln,thr,[0]))
cols=allc
Lp,Ln,thr=2,12,1.0
for c in allc: print(c, stat([c],Lp,Ln,thr,[23,0]))
