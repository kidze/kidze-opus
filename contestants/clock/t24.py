from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
T1=pd.Timestamp('2022-12-31 23:59',tz='UTC')
Lp,Ln,thr=2,12,1.0
for name,cols in (("alts",['ada','doge','xrp','sol']),("btc/eth",['btc','eth'])):
  z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[cols]; nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
  P=(-np.sign(z)*nxt*1e4).where(z.abs()>thr).loc[:'2023-12-31']
  rows=[]
  for E in range(24):
    q=P[np.asarray(P.index.hour==E)]
    rows.append((E,*[np.nanmean(q.loc[str(y)].values) for y in (2020,2021,2022)]))
  print(name,"(gross reversal bps; cost 20)"); print(pd.DataFrame(rows,columns=['E','y20','y21','y22']).round(0).T.to_string(header=False))
