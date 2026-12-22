import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import pandas as pd, numpy as np
from opus.data import load_dev
B = load_dev()
COINS = B.coins
H1 = B.resample("1h")
C1 = H1.close.copy()         # hourly closes, index = open time; value known at open+1h
R1 = np.log(C1).diff()       # log ret of hour ending at index+1h
LIST = C1.notna()
YEARS = pd.Timedelta(days=365.25)

def xs_weights(sig, gross=1.0, min_n=4, mode="rank"):
    """dollar-neutral weights from cross-sectional signal frame (NaN = not eligible). sum|w|=gross."""
    s = sig.copy()
    n = s.notna().sum(axis=1)
    if mode == "rank":
        rk = s.rank(axis=1)
        z = rk.sub(rk.mean(axis=1), axis=0)
    else:
        z = s.sub(s.mean(axis=1), axis=0)
    z = z.div(z.abs().sum(axis=1), axis=0) * gross
    z[n < min_n] = np.nan
    return z.fillna(0.0)

def sim(w, fee=0.001, start="2020-01-01", end=None, fund=None):
    """w: hourly weights decided at hour close (index=open time of that hour bar). pnl next hour."""
    w = w.reindex(C1.index).fillna(0.0)
    r = (C1.shift(-1)/C1 - 1).fillna(0.0)  # return over the hour after index+1h?? see below
    # w at index t is decided at close of hour bar t (time t+1h). return from t+1h to t+2h = C1[t+1]/C1[t]-1 ... C1 index t holds close at t+1h.
    pnl = (w * r).sum(axis=1)
    turn = w.diff().abs().sum(axis=1).fillna(0.0)
    net = pnl - fee*turn
    if fund is not None: net = net - fund
    net = net.loc[start:end]
    return net, turn.loc[start:end]

def stats(net, turn=None, scale=None, target=0.20):
    # scale to 20% dd (approximate: scale returns linearly, compounding)
    def path(s): 
        return (1+net*s).cumprod()
    def dd(s):
        p = path(s); return (p/p.cummax()-1).min()
    if scale is None:
        lo, hi = 0.0, 50.0
        for _ in range(40):
            mid=(lo+hi)/2
            if dd(mid) > -target: lo=mid
            else: hi=mid
        scale=lo
    p = path(scale)
    yrs = (net.index[-1]-net.index[0])/YEARS
    cagr = p.iloc[-1]**(1/yrs)-1 if p.iloc[-1]>0 else -1
    mdd = (p/p.cummax()-1).min()
    sh = net.mean()/net.std()*np.sqrt(24*365) if net.std()>0 else 0
    return dict(scale=round(scale,2), cagr=round(cagr,3), mdd=round(mdd,3), calmar=round(cagr/abs(mdd),2) if mdd<0 else np.nan, sharpe=round(sh,2),
                turn_yr=round(turn.sum()/yrs,1) if turn is not None else None)

def peryear(net, scale):
    out={}
    for y in range(2020,2024):
        x = net.loc[str(y)]
        out[y]=round(float((1+x*scale).prod()-1),3)
    return out

def hold(w, reb, offset=None):
    """update weights only at hours where (hour_of_epoch % reb == reb-1) (close of that hour); else hold."""
    hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
    mask = (hrs % reb) == (reb-1)
    return w[mask].reindex(w.index).ffill()

def pysharpe(net):
    out={}
    for y in range(2020,2024):
        x=net.loc[str(y)] if str(y) in net.index.year.astype(str) else None
        if x is None or len(x)==0: continue
        out[y]=round(float(x.mean()/x.std()*np.sqrt(24*365)),2) if x.std()>0 else 0
    return out

LR = np.log(C1)
def zsig(lb, volwin=720, volnorm=True):
    ret = LR.diff(lb)
    if volnorm:
        v = R1.rolling(volwin, min_periods=volwin//2).std()*np.sqrt(lb)
        ret = ret/v
    return ret

def cs_z(sig, clip=2.0):
    m = sig.mean(axis=1); s = sig.std(axis=1)
    z = sig.sub(m,axis=0).div(s,axis=0)
    return z.clip(-clip,clip)

def band_hold(target, reb, thr):
    """target hourly frame; evaluate at reb-hour closes; switch to target only if L1 dist > thr."""
    hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
    T = target.fillna(0.0).to_numpy()
    out = np.zeros_like(T)
    cur = np.zeros(T.shape[1])
    for i in range(len(T)):
        if hrs[i] % reb == reb-1:
            if np.abs(T[i]-cur).sum() > thr:
                cur = T[i].copy()
        out[i]=cur
    return pd.DataFrame(out, index=target.index, columns=target.columns)

def norm_gross(z, gross=1.0, min_n=4):
    n = z.notna().sum(axis=1)
    z = z.sub(z.mean(axis=1),axis=0)   # dollar neutral
    z = z.div(z.abs().sum(axis=1),axis=0)*gross
    z[n<min_n]=np.nan
    return z.fillna(0.0)

def gsh(net): return round(float(net.mean()/net.std()*np.sqrt(24*365)),2)

def rolling_beta(win=720):
    """beta of each coin hourly log-ret vs BTC, causal (uses returns through index hour)."""
    btc = R1["btc"]
    cov = R1.rolling(win, min_periods=win//2).cov(btc)
    var = btc.rolling(win, min_periods=win//2).var()
    return cov.div(var, axis=0)

BETA = rolling_beta(720)
def resid_sig(lb):
    ret = LR.diff(lb)
    bt = BETA.shift(0)
    return ret.sub(bt.mul(ret["btc"],axis=0))

def beta_neutral(w):
    """add BTC hedge so sum(w_i*beta_i) ~ 0 (beta btc=1). w: alt weights (btc col ignored->recomputed)."""
    w = w.copy()
    alt = w.drop(columns="btc")
    hedge = -(alt*BETA.drop(columns="btc")).sum(axis=1)
    w["btc"] = hedge.fillna(0.0)
    return w

VOL = R1.rolling(720, min_periods=360).std()
def build(lbs, volnorm=False, invvol=False, resid=False, reb=12, thr=0.0, clip=2.0, rank=False):
    sigs=[]
    for lb in lbs:
        s = resid_sig(lb) if resid else LR.diff(lb)
        if volnorm: s = s/(VOL*np.sqrt(lb))
        if resid: s["btc"]=np.nan
        sigs.append(cs_z(s, clip))
    z = sum(sigs)/len(sigs)
    if resid: z["btc"]=np.nan
    z = z.sub(z.mean(axis=1),axis=0) if False else z
    if invvol:
        z = z.div(VOL/VOL.mean(axis=1).values[:,None] if False else VOL.div(VOL.mean(axis=1),axis=0))
    tgt = norm_gross(z, min_n=3 if resid else 4)
    if resid: tgt = beta_neutral(tgt)
    return band_hold(tgt, reb, thr)

def volmanage(w, win=24*30, target=0.015, cap=3.0, floor=0.3):
    """scale weights by target/(trailing std of this book's own hourly return); causal; updated daily."""
    net,_ = sim(w, start="2019-01-01")
    sd = net.rolling(win, min_periods=win//2).std()
    s = (target/sd).clip(floor, cap).shift(0)
    # update once a day to avoid constant re-sizing
    hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
    s = s[(hrs%24)==23].reindex(C1.index).ffill()
    return w.mul(s.fillna(1.0), axis=0)

def ts_ratio(lbs, reb=12, thr=0.0, invvol=False, soft=None, hedge=True):
    s = sum(np.sign(resid_sig(lb)) if soft is None else np.tanh(resid_sig(lb)/(soft*VOL*np.sqrt(lb))) for lb in lbs)/len(lbs)
    s["btc"]=np.nan
    n = s.notna().sum(axis=1)
    if invvol:
        iv = (1/VOL).drop(columns="btc"); iv = iv.div(iv.mean(axis=1),axis=0); s = s*iv.reindex(columns=s.columns)
    tgt = s.div(n,axis=0).fillna(0.0).mul((n>=2).astype(float),axis=0)
    if hedge: tgt = beta_neutral(tgt)
    return band_hold(tgt, reb, thr)
def rep(w,label,fee=0.001):
    net,turn = sim(w,fee=fee); g,_=sim(w,fee=0); st=stats(net,turn)
    print(label,'| net',gsh(net),'gross',gsh(g),'turn',st['turn_yr'],'calmar',st['calmar'],'cagr',st['cagr'],'sc',st['scale'], pysharpe(net))
    return net

def band_hold_ph(target, reb, thr, phase=0):
    hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
    T = target.fillna(0.0).to_numpy(); out = np.zeros_like(T); cur = np.zeros(T.shape[1])
    for i in range(len(T)):
        if (hrs[i]-phase) % reb == reb-1:
            if np.abs(T[i]-cur).sum() > thr: cur = T[i].copy()
        out[i]=cur
    return pd.DataFrame(out, index=target.index, columns=target.columns)
def ts_target(lbs, soft=None):
    s = sum(np.sign(resid_sig(lb)) if soft is None else np.tanh(resid_sig(lb)/(soft*VOL*np.sqrt(lb))) for lb in lbs)/len(lbs)
    s["btc"]=np.nan
    n = s.notna().sum(axis=1)
    tgt = s.div(n,axis=0).fillna(0.0).mul((n>=2).astype(float),axis=0)
    return beta_neutral(tgt)
