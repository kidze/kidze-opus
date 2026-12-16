import warnings; warnings.filterwarnings("ignore")
from lib import *

@njit(cache=True)
def sq_dir(close, high, low, atr, sqz, mom, k, maxhold, lookback, shorts, longs):
    """enter when squeeze releases (sqz was True within last `lookback` bars and now False) in direction of mom sign.
    Exit: chandelier trail k*atr from extreme close, or time stop maxhold bars, or mom sign flip."""
    n = len(close); d = np.zeros(n); pos = 0; ext = 0.0; held = 0; since = 10**9
    for i in range(n):
        if np.isnan(close[i]) or np.isnan(atr[i]) or np.isnan(mom[i]):
            d[i]=0; pos=0; continue
        if sqz[i]: since = 0
        else: since += 1
        if pos == 1:
            held += 1
            if close[i] > ext: ext = close[i]
            if close[i] < ext - k*atr[i] or held >= maxhold or mom[i] < 0: pos = 0
        elif pos == -1:
            held += 1
            if close[i] < ext: ext = close[i]
            if close[i] > ext + k*atr[i] or held >= maxhold or mom[i] > 0: pos = 0
        if pos == 0 and (not sqz[i]) and since <= lookback and since >= 1:
            # released within last `lookback` bars
            if mom[i] > 0 and longs and close[i] > ext*0 : pos = 1; ext = close[i]; held = 0; since = 10**9
            elif mom[i] < 0 and shorts: pos = -1; ext = close[i]; held = 0; since = 10**9
        d[i] = pos
    return d

def build_sq(tf, bbn=20, bbk=2.0, kcn=20, kck=1.5, k=3.0, maxhold=60, lookback=3, momn=20, tgt=0.02, vwin=30, shorts=True):
    d = htf(tf); c = d.close
    bpd = pd.Timedelta("1D")/pd.Timedelta(tf)
    ma = c.rolling(bbn).mean(); sd = c.rolling(bbn).std()
    bbu, bbl = ma+bbk*sd, ma-bbk*sd
    a = atr_df(d, kcn); kma = c.ewm(span=kcn, adjust=False).mean()
    kcu, kcl = kma+kck*a, kma-kck*a
    sqz = (bbu<kcu)&(bbl>kcl)
    mom = c - c.rolling(momn).mean()   # simple momentum: close vs SMA
    ret = np.log(c).diff(); vol = ret.rolling(int(vwin*bpd)).std()*np.sqrt(bpd)
    atr = atr_df(d,14)
    w = pd.DataFrame(0.0, index=d.index, columns=c.columns)
    for x in c.columns:
        dr = pd.Series(sq_dir(c[x].to_numpy(), d.high[x].to_numpy(), d.low[x].to_numpy(), atr[x].to_numpy(), sqz[x].to_numpy(), mom[x].to_numpy(), float(k), maxhold, lookback, shorts, True), index=d.index)
        entry = (dr != dr.shift(1)) & (dr != 0)
        sz = (tgt/vol[x]).clip(upper=3).where(entry).ffill()
        w[x] = (dr*sz).fillna(0.0)
    return d.to_5m(w), sqz

if __name__=="__main__":
    for tf in ["1h","4h"]:
        for kck in [1.0,1.5]:
            for k in [2.0,3.0,5.0]:
                for mh in [30,90]:
                    w,sqz = build_sq(tf, kck=kck, k=k, maxhold=mh*(6 if tf=="1h" else 1))
                    o,_ = ev(w, rebalance="1D"); show(f"sq {tf} kck{kck} k{k} mh{mh}", o)
