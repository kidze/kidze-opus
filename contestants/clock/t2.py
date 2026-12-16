from h import *
vol = LR.rolling(24*30).std()
def grid(Lp,Ln,thr,years=(2020,2021,2022)):
    prev = LR.rolling(Lp).sum(); nxt = LR.rolling(Ln).sum().shift(-Ln)
    z = prev/(vol*np.sqrt(Lp))
    rows=[]
    for E in range(24):
        m = np.asarray(LR.index.hour==E)
        zz=z[m]; nn=nxt[m]
        sel = (zz.abs()>thr)
        pnl = (np.sign(zz)*nn)[sel].stack()*1e4-20
        pnl = pnl.dropna()
        yr = pnl.groupby(pnl.index.get_level_values(0).year).agg(['mean','size'])
        row=[E,pnl.loc[:pd.Timestamp('2022-12-31',tz='UTC')].mean() if len(pnl) else np.nan]
        for y in years:
            row+= [yr['mean'].get(y,np.nan), yr['size'].get(y,0)]
        rows.append(row)
    cols=['E','net']+[f'{p}{y%100}' for y in years for p in ('m','n')]
    return pd.DataFrame(rows,columns=cols).round(1)
for Lp,Ln,thr in ((12,8,1.0),(12,4,1.0),(24,8,1.0),(6,4,1.0)):
    print(Lp,Ln,thr); print(grid(Lp,Ln,thr).to_string(index=False))
