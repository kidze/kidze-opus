import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet")
lr = np.log(c)
def pzs(cb, px, win):
    p = np.log(cb) - np.log(px)
    return (p - p.rolling(win, min_periods=win//2).mean())/p.rolling(win, min_periods=win//2).std()
pb = pzs(ext.cb_btc, c.btc, 168); pe = pzs(ext.cb_eth, c.eth, 168)
pcomb = (pb+pe)/2
for name, z in [("btc", pb), ("eth", pe), ("comb", pcomb)]:
    for coin in ["btc","eth","sol","xrp","ada","doge"]:
        f8 = (lr[coin].shift(-8)-lr[coin])*1e4
        df = pd.DataFrame({"z":z, "f":f8}).dropna(); df=df[df.index>="2020-01-01"]
        hi = df[df.z>1].groupby(df[df.z>1].index.year).f.mean(); lo = df[df.z<-1].groupby(df[df.z<-1].index.year).f.mean()
        print(name, coin, "hi-lo by yr:", (hi-lo).round(0).tolist())
# simple strategy: hold sign of smoothed z over next hour, check per-year net with turnover
def strat(z, coin, thr, hold_smooth):
    zz = z.ewm(span=hold_smooth).mean() if hold_smooth>1 else z
    pos = pd.Series(np.where(zz>thr,1.0,np.where(zz<-thr,-1.0,np.nan)), index=z.index)
    pos = pos.ffill(limit=None)  # hold until opposite
    r = lr[coin].diff().shift(-1)
    pnl = pos*r - pos.diff().abs().fillna(0)*0.001
    pnl = pnl[pnl.index>="2020-01-01"]
    return pnl
for coin in ["btc","eth","sol"]:
    for thr in [0.5,1.0,1.5]:
        for sm in [1,4,12]:
            p = strat(pcomb, coin, thr, sm)
            ann = p.groupby(p.index.year).sum()
            nt = (strat(pcomb, coin, thr, sm)!=0).sum()
            print(coin, thr, sm, "yr:", (ann*100).round(0).tolist(), "sharpe", round(p.mean()/p.std()*np.sqrt(8760),2))
