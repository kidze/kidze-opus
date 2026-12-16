import warnings; warnings.filterwarnings("ignore")
from s4 import *
d,f = feats("4h")
def build3(tf, N, M, k, okfun, tgt=0.02, vwin=30):
    d,f = feats(tf)
    bpd = pd.Timedelta("1D")/pd.Timedelta(tf)
    ret = np.log(d.close).diff()
    vol = ret.rolling(int(vwin*bpd)).std()*np.sqrt(bpd)
    w = pd.DataFrame(0.0, index=d.index, columns=d.close.columns)
    for c in d.close.columns:
        okL, okS = okfun(d, f, c)
        dr = pd.Series(chan_dir2(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), f['atr'][c].to_numpy(), N, M, float(k), okL.fillna(False).to_numpy(), okS.fillna(False).to_numpy(), False), index=d.index)
        entry = (dr != dr.shift(1)) & (dr != 0)
        sz = (tgt/vol[c]).clip(upper=3).where(entry).ffill()
        w[c] = (dr*sz).fillna(0.0)
    return w
def ens3(tf, P, okfun, **kw):
    ws=[build3(tf,N,M,k,okfun,**kw) for N,M,k in P]; return sum(ws)/len(ws)
P = [(40,20,0),(80,40,0),(160,80,0)]
def mk(L, expand, shortreg=True, longreg=True):
    def fn(d,f,c):
        sma = d.close[c].rolling(L*6).mean() if L else None
        e = (f['expand'][c]>expand) if expand else pd.Series(True,index=d.index)
        okL = e & ((d.close[c]>sma) if (L and longreg) else True)
        okS = e & ((d.close[c]<sma) if (L and shortreg) else True)
        return okL, okS
    return fn
for L in [0,50,100,200]:
    for ex in [0,1.0]:
        w = d.to_5m(ens3("4h",P,mk(L,ex)))
        o,_ = ev(w, rebalance="1D"); show(f"reg L{L} exp{ex}", o)
# only short regime filter
for L in [100,200]:
    w = d.to_5m(ens3("4h",P,mk(L,1.0,shortreg=True,longreg=False)))
    o,_ = ev(w, rebalance="1D"); show(f"shortreg-only L{L} exp1", o)
