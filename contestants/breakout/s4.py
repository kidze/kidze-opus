from lib import *
def feats(tf):
    d = htf(tf)
    f = {}
    c = d.close
    a10 = atr_df(d,10); a60 = atr_df(d,60)
    f['expand'] = (a10/a60)
    sd = c.rolling(20).std(); bw = sd/c.rolling(20).mean()
    f['bw'] = bw
    f['bwpct'] = bw.rolling(180).rank(pct=True)
    f['sq'] = f['bwpct'].rolling(12).min()          # min recent squeeze percentile
    f['er'] = (c.diff(30).abs() / c.diff().abs().rolling(30).sum())   # efficiency ratio
    f['atr'] = atr_df(d,14)
    return d, f

def build2(tf, N, M, k, filt=None, shorts=True, tgt=0.02, vwin=30, Ns=None):
    d, f = feats(tf)
    bpd = pd.Timedelta("1D")/pd.Timedelta(tf)
    ret = np.log(d.close).diff()
    vol = ret.rolling(int(vwin*bpd)).std()*np.sqrt(bpd)
    w = pd.DataFrame(0.0, index=d.index, columns=d.close.columns)
    for c in d.close.columns:
        ok = np.ones(len(d.index), bool) if filt is None else filt(f, c).fillna(False).to_numpy()
        dr = pd.Series(chan_dir(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), f['atr'][c].to_numpy(), N, M, float(k), shorts, ok, True), index=d.index)
        entry = (dr != dr.shift(1)) & (dr != 0)
        sz = (tgt/vol[c]).clip(upper=3).where(entry).ffill()
        w[c] = (dr*sz).fillna(0.0)
    return w   # HTF-grid weights

def ens(tf, params, filt=None, **kw):
    ws = [build2(tf, N, M, k, filt, **kw) for N,M,k in params]
    return sum(ws)/len(ws)

if __name__=="__main__":
    d,_ = feats("4h")
    P = [(30,15,0),(60,30,3),(90,45,0),(120,60,5),(180,90,0)]
    filts = {
     "none": None,
     "expand>1": lambda f,c: f['expand'][c]>1.0,
     "expand>1.2": lambda f,c: f['expand'][c]>1.2,
     "sq<0.3": lambda f,c: f['sq'][c]<0.3,
     "sq<0.15": lambda f,c: f['sq'][c]<0.15,
     "er>0.2": lambda f,c: f['er'][c]>0.2,
     "bwpct>0.5": lambda f,c: f['bwpct'][c]>0.5,
    }
    for name,fl in filts.items():
        for p in P:
            w = d.to_5m(build2("4h", *p, filt=fl))
            o,_ = ev(w, rebalance="1D"); show(f"{name} N{p[0]}", o)
        print()
