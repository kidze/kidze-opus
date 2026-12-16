from h import *
def stats(Lp,Ln,thr,Es,vw=720,side=0):
    vol = LR.rolling(vw).std()
    prev = LR.rolling(Lp).sum(); nxt = LR.rolling(Ln).sum().shift(-Ln)
    z = prev/(vol*np.sqrt(Lp))
    m = np.asarray(LR.index.hour.isin(Es))
    zz=z[m]; nn=nxt[m]
    sel=(zz.abs()>thr)
    if side>0: sel&=(zz>0)
    if side<0: sel&=(zz<0)
    pnl=((np.sign(zz)*nn)[sel].stack()*1e4-20).dropna()
    pnl=pnl.loc[:pd.Timestamp('2022-12-31 23:59',tz='UTC')]
    yr=pnl.groupby(pnl.index.get_level_values(0).year).mean()
    return pnl.mean(), len(pnl), [round(yr.get(y,np.nan),1) for y in (2020,2021,2022)]
Es=[18,19,20,21,22]
print("thr sweep Lp12 Ln8");
for thr in (0.5,0.75,1.0,1.25,1.5,2.0): print(thr,stats(12,8,thr,Es))
print("Lp sweep thr1")
for Lp in (6,8,12,16,24,36): print(Lp,stats(Lp,8,1.0,Es))
print("Ln sweep")
for Ln in (4,6,8,10,12,16,24): print(Ln,stats(12,Ln,1.0,Es))
print("side");
print(stats(12,8,1.0,Es,side=1)); print(stats(12,8,1.0,Es,side=-1))
print("volwin")
for vw in (240,720,2160): print(vw,stats(12,8,1.0,Es,vw=vw))
