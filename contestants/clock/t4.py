from h import *
vol = LR.rolling(720).std()
def run(E,anchor,Ln,thr):
    Lp=(E+1-anchor)%24 or 24
    prev=LR.rolling(Lp).sum(); nxt=LR.rolling(Ln).sum().shift(-Ln)
    z=prev/(vol*np.sqrt(Lp))
    m=np.asarray(LR.index.hour==E)
    zz=z[m]; nn=nxt[m]
    sel=zz.abs()>thr
    pnl=((np.sign(zz)*nn)[sel].stack()*1e4-20).dropna()
    pnl=pnl.loc[:pd.Timestamp('2022-12-31 23:59',tz='UTC')]
    yr=pnl.groupby(pnl.index.get_level_values(0).year).mean()
    return round(pnl.mean(),1),len(pnl),[round(yr.get(y,np.nan),1) for y in (2020,2021,2022)]
for E in (20,21,22):
  for anchor in (0,4,6,8,10,12,13,14,16):
    print(E,anchor,run(E,anchor,10,1.0))
