from h import *
import sys
vol = LR.rolling(720).std()
coins=['ada','doge','xrp','sol']
def grid(Lp,Ln,thr,coins):
    prev=LR.rolling(Lp).sum(); nxt=LR.rolling(Ln).sum().shift(-Ln)
    z=(prev/(vol*np.sqrt(Lp)))[coins]
    rows=[]
    for E in range(24):
        m=np.asarray(LR.index.hour==E)
        zz=z[m]; nn=nxt[coins][m]; sel=zz.abs()>thr
        p=((np.sign(zz)*nn)*1e4).where(sel).loc[:pd.Timestamp('2022-12-31 23:59',tz='UTC')]
        yr=p.groupby(p.index.year).apply(lambda d: np.nanmean(d.values))
        rows.append((E,np.nanmean(p.values)-20,*(yr.get(y,np.nan)-20 for y in (2020,2021,2022)), int(p.notna().sum().sum())))
    return pd.DataFrame(rows,columns="E net y20 y21 y22 n".split()).round(1)
for Lp,Ln in ((12,10),(6,6),(24,12)):
    print(Lp,Ln); print(grid(Lp,Ln,1.0,coins).to_string(index=False))
