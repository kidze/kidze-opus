from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
T1=pd.Timestamp('2022-12-31 23:59',tz='UTC')
for name,cols in (("alts",['ada','doge','xrp','sol']),("btc/eth",['btc','eth'])):
  print(name)
  for Lp in (1,2,4):
    z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[cols]
    for Ln in (1,2,4,8):
      nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
      for thr in (2,3,4):
        sel=(z.abs()>thr)
        p=(np.sign(z)*nxt*1e4).where(sel).loc[:T1]
        ys=[np.nanmean(p.loc[str(y)].values) for y in (2020,2021,2022)]
        n=int(np.isfinite(p.values).sum())
        print(f"Lp{Lp} Ln{Ln} thr{thr} n{n} gross(mom+) y20/21/22:",[round(y,1) for y in ys])
