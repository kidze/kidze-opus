import warnings; warnings.filterwarnings("ignore")
from lib import *

@njit(cache=True)
def imp_dir(close, atr, trig, H, k, flip):
    n = len(close); d = np.zeros(n); pos = 0; ext = 0.0; left = 0
    for i in range(n):
        if np.isnan(close[i]) or np.isnan(atr[i]):
            d[i]=0; pos=0; left=0; continue
        if pos != 0:
            left -= 1
            if pos == 1:
                if close[i] > ext: ext = close[i]
                if left <= 0 or (k > 0 and close[i] < ext - k*atr[i]): pos = 0
            else:
                if close[i] < ext: ext = close[i]
                if left <= 0 or (k > 0 and close[i] > ext + k*atr[i]): pos = 0
        t = trig[i]
        if t != 0:
            if pos == 0 or (pos == t):
                if pos == 0: ext = close[i]
                pos = t; left = H
            elif flip:
                pos = t; left = H; ext = close[i]
        d[i] = pos
    return d

def build_imp(tf, m=2.0, H=24, k=0.0, q=0.75, atrn=14, tgt=0.02, vwin=30, shorts=True, flip=True, ffilter=None):
    d = htf(tf); c = d.close
    bpd = pd.Timedelta("1D")/pd.Timedelta(tf)
    a = atr_df(d, atrn)
    prev = a.shift(1)
    tr = d.high-d.low
    pos = (c-d.low)/(d.high-d.low)
    big = tr > m*prev
    trig = (big & (pos>q)).astype(int) - (big & (pos<1-q)).astype(int)*(1 if shorts else 0)
    if ffilter is not None: trig = trig.where(ffilter(d), 0)
    ret = np.log(c).diff(); vol = ret.rolling(int(vwin*bpd)).std()*np.sqrt(bpd)
    w = pd.DataFrame(0.0, index=d.index, columns=c.columns)
    for x in c.columns:
        dr = pd.Series(imp_dir(c[x].to_numpy(), a[x].to_numpy(), trig[x].to_numpy().astype(np.int64), H, float(k), flip), index=d.index)
        entry = (dr != dr.shift(1)) & (dr != 0)
        sz = (tgt/vol[x]).clip(upper=3).where(entry).ffill()
        w[x] = (dr*sz).fillna(0.0)
    return d.to_5m(w)

if __name__=="__main__":
    for tf in ["4h","1h"]:
        for m in [1.5,2.0,3.0]:
            for H in ([6,12,24,48] if tf=="4h" else [24,72,144]):
                for k in [0,4]:
                    w = build_imp(tf,m,H,k)
                    o,_ = ev(w, rebalance="1D"); show(f"imp {tf} m{m} H{H} k{k}", o)
