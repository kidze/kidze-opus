import warnings; warnings.filterwarnings("ignore")
from s8 import *

def ens_dir(tf, P, okfun):
    """average direction over components, on HTF grid"""
    d,f = feats(tf)
    Ds=[]
    for N,M,k in P:
        D = pd.DataFrame(0.0,index=d.index,columns=d.close.columns)
        for c in d.close.columns:
            okL, okS = okfun(d,f,c)
            D[c] = chan_dir2(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), f['atr'][c].to_numpy(), N, M, float(k), okL.fillna(False).to_numpy(), okS.fillna(False).to_numpy(), False)
        Ds.append(D)
    return d, sum(Ds)/len(Ds)

def sized(d, D, tgt=0.02, vwin=30, pvol=None, covwin=60, cap=3.0, q=0.05):
    """daily-updated vol sizing + optional portfolio vol cap. returns 5m weights."""
    b = bars()
    d1 = b.resample("1D")
    r1 = np.log(d1.close).diff()
    vol1 = r1.rolling(vwin).std()
    size1 = (tgt/vol1).clip(upper=cap)
    # sample daily value on 4h grid (visible after the daily bar closed)
    size = d1.to_5m(size1)
    size = size.reindex(d.index, method="ffill")  # d index = 4h open times; take value at that 5m row (open time of HTF bar)
    W = D*size
    if pvol is not None:
        # trailing covariance on daily returns, evaluated daily
        cov = {}
        W5 = W
        ps = pd.Series(1.0, index=d.index)
        days = d1.index
        # compute at each daily close using weights at 4h bars: approximate with per-bar loop on bars at day boundaries only
        covs = r1.rolling(covwin, min_periods=30).cov()
        scal_d = pd.Series(1.0, index=days)
        # weights at daily boundary (use 4h bar index hour==20 -> closes 00:00)
        for t in days:
            tt = t - pd.Timedelta("4h")   # last 4h bar of previous day opens at t-4h; its close = t
            if tt not in W.index: continue
            wv = W.loc[tt].to_numpy()
            try: C = covs.loc[t - pd.Timedelta("1D")].to_numpy()
            except KeyError: continue
            C = np.nan_to_num(C)
            v = float(wv @ C @ wv)**0.5
            if v > 0: scal_d[t] = min(1.0, pvol/v)
        sc = d1.to_5m(scal_d).reindex(d.index, method="ffill").fillna(1.0)
        sc = (sc*10).round()/10
        W = W.mul(sc, axis=0)
    return W

if __name__=="__main__":
    P = [(40,20,0),(80,40,0),(160,80,0)]
    exp1 = lambda d,f,c: ((f['expand'][c]>1.0),(f['expand'][c]>1.0))
    d,D = ens_dir("4h",P,exp1)
    for pv in [None, 0.06, 0.04, 0.03]:
        W = sized(d,D,pvol=pv)
        w5 = d.to_5m(W)
        o,_ = ev(w5, rebalance="1D"); show(f"dyn size pvol={pv}", o)
