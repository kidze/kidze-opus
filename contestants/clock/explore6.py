import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev()
d = bars.resample("1h")
lr = np.log(d.close/d.close.shift(1))
vol = lr.rolling(24*30).std()      # hourly vol, 30d
def table(h0=22,Lp=12,Ln=8):
    prev = lr.rolling(Lp).sum(); nxt = lr.rolling(Ln).sum().shift(-Ln)
    z = prev/(vol*np.sqrt(Lp))
    m = lr.index.hour==h0
    df = pd.DataFrame({'z':z[m].stack(),'n':nxt[m].stack(), 'v':(vol[m]*np.sqrt(Ln)).stack()}).dropna()
    df = df.loc['2020':'2023']
    df['pnl']=np.sign(df.z)*df.n*1e4
    df['az']=df.z.abs()
    df['q']=pd.qcut(df.az,5,labels=False)
    df['yr']=df.index.get_level_values(0).year
    print("h0",h0,"Lp",Lp,"Ln",Ln)
    print(df.groupby('q').agg(az=('az','mean'),pnl=('pnl','mean'),vol=('v',lambda s:s.mean()*1e4),n=('pnl','size')).round(1))
    print(df.groupby(['q','yr']).pnl.mean().unstack().round(1))
    # pnl normalised by forward vol (info ratio-ish)
    return df
df=table(22,12,8)
df=table(21,12,8)
df=table(20,24,8)
print(df.groupby('yr').az.describe())
print(df.groupby('yr').size())
