import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet")
lr = np.log(c); R = lr.diff().shift(-1)  # return of next hour
coins = list(c.columns)
def z_of(win, kind="z"):
    out=[]
    for cb, px in [(ext.cb_btc, c.btc), (ext.cb_eth, c.eth)]:
        p = np.log(cb) - np.log(px)
        m = p.ewm(span=win, min_periods=win//2).mean(); s = (p-m).ewm(span=win, min_periods=win//2).std()
        out.append((p-m)/s)
    return (out[0]+out[1])/2
def run(z, sm, thr, mode, cost=0.001):
    zz = z.ewm(span=sm).mean() if sm>1 else z
    if mode=="disc":
        pos = pd.Series(np.where(zz>thr,1.0,np.where(zz<-thr,-1.0,np.nan)), index=z.index).ffill().fillna(0)
    elif mode=="band":  # flat in the middle
        pos = pd.Series(np.where(zz>thr,1.0,np.where(zz<-thr,-1.0,0.0)), index=z.index)
    else:
        pos = (zz/thr).clip(-1,1).round(1)
    P = pd.DataFrame({k:pos for k in coins})/6
    P = P.where(c.notna(), 0)
    pnl = (P*R).sum(axis=1) - P.diff().abs().sum(axis=1)*cost
    pnl = pnl[(pnl.index>="2020-01-01")]
    yr = pnl.groupby(pnl.index.year).agg(lambda x: x.mean()/x.std()*np.sqrt(8760))
    nav = pnl.cumsum(); dd = (nav-nav.cummax()).min()
    to = P.diff().abs().sum(axis=1)[P.index>="2020-01-01"].sum()/6
    return yr, pnl.mean()*8760, dd, to
rows=[]
for win in [48, 168, 336, 720]:
    z = z_of(win)
    for sm in [1,3,6,12]:
        for thr,mode in [(0.5,"disc"),(1.0,"disc"),(1.0,"band"),(1.5,"band"),(1.0,"cont"),(2.0,"cont")]:
            yr, ann, dd, to = run(z, sm, thr, mode)
            rows.append((win,sm,thr,mode, round(ann*100,1), round(dd*100,1), round(ann/-dd,2), round(to/6,0), *yr.round(2).tolist()))
df = pd.DataFrame(rows, columns=["win","sm","thr","mode","ann%","dd%","cal","to/yr","s20","s21","s22","s23","s24","s25"])
pd.set_option("display.width",200); print(df.sort_values("cal",ascending=False).to_string())
