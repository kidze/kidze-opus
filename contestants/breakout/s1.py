from lib import *
b = bars()
def build(tf, N, M, k, shorts=True, atrn=14, volwin=None, tgt=0.02):
    d = htf(tf)
    atr = atr_df(d, atrn)
    bpd = pd.Timedelta("1D")/pd.Timedelta(tf)
    ret = np.log(d.close).diff()
    vol = ret.rolling(int(30*bpd)).std()*np.sqrt(bpd)   # daily vol est
    w = pd.DataFrame(0.0, index=d.index, columns=d.close.columns)
    for c in d.close.columns:
        dr = chan_dir(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), atr[c].to_numpy(), N, M, float(k), shorts, np.ones(len(d.index),bool), True)
        dr = pd.Series(dr, index=d.index)
        # size frozen at entry: vol at the bar where direction changes
        entry = (dr != dr.shift(1)) & (dr != 0)
        sz = (tgt/vol[c]).clip(upper=3).where(entry).ffill()
        w[c] = (dr*sz).fillna(0.0)
    return d.to_5m(w)
if __name__=="__main__":
    import sys
    for tf in ["4h","1D"]:
        bpd = 24 if tf=="1h" else (6 if tf=="4h" else 1)
        for N in ([20,40,80,160] if tf=="4h" else [10,20,40,80]):
            for M in [N//2]:
                for k in [0, 3]:
                    w = build(tf, N, M, k)
                    o,_ = ev(w); show(f"{tf} N{N} M{M} k{k}", o)
