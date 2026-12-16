from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
T1=pd.Timestamp('2022-12-31 23:59',tz='UTC')
cols=['ada','doge','xrp','sol']
for Lp in (1,2):
    z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[cols]
    for Ln in (2,3,4,6,8):
      nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
      for thr in (3,3.5,4,5,6):
        sel=(z.abs()>thr)
        p=(-np.sign(z)*nxt*1e4).where(sel).loc[:T1]-20
        ys=[np.nanmean(p.loc[str(y)].values) for y in (2020,2021,2022)]
        n=[int(np.isfinite(p.loc[str(y)].values).sum()) for y in (2020,2021,2022)]
        print(f"Lp{Lp} Ln{Ln} thr{thr} n{n} net:",[round(y,1) for y in ys])
