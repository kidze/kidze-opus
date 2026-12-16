import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet")
lr = np.log(c); bk = lr.mean(axis=1)
def z_of(win):
    out=[]
    for cb, px in [(ext.cb_btc, c.btc), (ext.cb_eth, c.eth)]:
        p = np.log(cb) - np.log(px)
        m = p.ewm(span=win, min_periods=win//2).mean(); s = (p-m).ewm(span=win, min_periods=win//2).std()
        out.append((p-m)/s)
    return (out[0]+out[1])/2
z = z_of(168).ewm(span=3).mean()
for hz in [1,4,8,24,48]:
    f = (bk.shift(-hz)-bk)
    df = pd.DataFrame({"z":z,"f":f}).dropna(); df=df[df.index>="2020-01-01"]
    ic = df.groupby(df.index.to_period("Q")).apply(lambda d: d.z.corr(d.f))
    print(hz, ic.round(2).tolist()[-12:])
# raw premium level stats per quarter (bps)
p = (np.log(ext.cb_btc)-np.log(c.btc))*1e4
print(p.groupby(p.index.to_period("Q")).agg(["mean","std"]).round(1).tail(12).T)
