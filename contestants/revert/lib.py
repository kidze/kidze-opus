import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from numba import njit
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd

COINS = ["btc","eth","sol","xrp","ada","doge"]

def feats(bars, sig_win=2016):
    c = bars.close
    lc = np.log(c)
    r = lc.diff()
    # robust-ish vol: rolling std of 5m returns
    sig = r.rolling(sig_win, min_periods=sig_win//2).std()
    return lc, r, sig

def evalw(w, bars, start="2020-01-01", end="2023-01-01", fee=0.001, scale=1.0, rebalance=None, verbose=True, tag=""):
    start=pd.Timestamp(start,tz="UTC"); end=pd.Timestamp(end,tz="UTC")
    res = backtest(w, bars, start=start, end=end, fee=fee, scale=scale, rebalance=rebalance)
    m = res.metrics()
    if verbose:
        print(f"{tag} cagr={m['cagr']*100:.1f}% dd={m['max_dd']*100:.1f}% calmar={m['calmar']:.2f} tr/wk={m['trades_per_week']:.2f} n={m['n_trades']} win={m['win_rate']:.2f} avgret={m['avg_trade_ret']*1e4:.0f}bp pf={m['profit_factor']:.2f} expo={m['exposure']:.2f} "
              + " ".join(f"{k}:{v*100:.0f}%" for k,v in m['per_year'].items()))
    return res, m

@njit(cache=True)
def _panic_sm(z, close, sig, valid, thr, T, tp, sl, cool, w0, side, volw, hsig_L):
    # z: signed trigger (we enter when side*z... ) here z already oriented so that entry when z < -thr
    n = len(z)
    out = np.zeros(n)
    pos = 0
    ent = 0.0
    ebar = -10**9
    ehs = 0.0
    lastexit = -10**9
    wpos = 0.0
    for t in range(n):
        if pos != 0:
            hold = t - ebar
            ret = side*(close[t]/ent - 1.0)
            ex = False
            if hold >= T: ex = True
            elif tp > 0 and ret >= tp*ehs: ex = True
            elif sl > 0 and ret <= -sl*ehs: ex = True
            if ex and valid[t]:
                pos = 0; lastexit = t; wpos = 0.0
            else:
                out[t] = wpos
                continue
        if pos == 0 and valid[t] and t - lastexit >= cool and z[t] == z[t] and z[t] < -thr and sig[t] == sig[t]:
            hs = sig[t]*np.sqrt(hsig_L)
            pos = 1; ent = close[t]; ebar = t; ehs = hs
            if volw > 0:
                wpos = side*min(w0, volw/hs) if hs > 0 else 0.0
            else:
                wpos = side*w0
            out[t] = wpos
    return out

def panic_weights(bars, L=48, thr=4.0, T=48, tp=0.0, sl=0.0, cool=48, w0=0.5, volw=0.0, sig_win=2016,
                  long=True, short=False, coins=None, sigL=None, trend=None):
    lc, r, sig = feats(bars, sig_win)
    close = bars.close.to_numpy(float); valid = bars.valid.to_numpy(bool)
    zl = (lc.diff(L)/(sig*np.sqrt(L))).to_numpy(float)
    W = np.zeros(close.shape)
    sg = sig.to_numpy(float)
    for j,c in enumerate(bars.coins):
        if coins is not None and c not in coins: continue
        if long:
            W[:,j] += _panic_sm(zl[:,j], close[:,j], sg[:,j], valid[:,j], thr, T, tp, sl, cool, w0, 1.0, volw, L)
        if short:
            W[:,j] += _panic_sm(-zl[:,j], close[:,j], sg[:,j], valid[:,j], thr, T, tp, sl, cool, w0, -1.0, volw, L)
    return pd.DataFrame(W, index=bars.index, columns=bars.coins)

@njit(cache=True)
def _port_sm(Z, close, sig, valid, thr, T, tp, sl, cool, w0, volw, hsig_L, gmax, kmax, side):
    """Z: (n,m) oriented score; enter side when Z < -thr. Portfolio caps: sum |w| <= gmax, at most kmax positions."""
    n, m = Z.shape
    out = np.zeros((n, m))
    pos = np.zeros(m, np.int64)
    ent = np.zeros(m); ebar = np.full(m, -10**9); ehs = np.zeros(m); lastex = np.full(m, -10**9); wp = np.zeros(m)
    for t in range(n):
        gross = 0.0; cnt = 0
        for j in range(m):
            if pos[j] != 0:
                hold = t - ebar[j]
                ret = side*(close[t, j]/ent[j] - 1.0)
                ex = False
                if hold >= T: ex = True
                elif tp > 0 and ret >= tp*ehs[j]: ex = True
                elif sl > 0 and ret <= -sl*ehs[j]: ex = True
                if ex and valid[t, j]:
                    pos[j] = 0; lastex[j] = t; wp[j] = 0.0
                else:
                    gross += abs(wp[j]); cnt += 1
        # candidates by most extreme score
        for _ in range(m):
            best = -1; bz = -thr
            for j in range(m):
                if pos[j] == 0 and valid[t, j] and t - lastex[j] >= cool and Z[t, j] == Z[t, j] and Z[t, j] < bz and sig[t, j] == sig[t, j]:
                    # prevent re-pick this bar
                    if out[t, j] == 0.0:
                        best = j; bz = Z[t, j]
            if best < 0: break
            j = best
            hs = sig[t, j]*np.sqrt(hsig_L)
            w = w0
            if volw > 0 and hs > 0: w = min(w0, volw/hs)
            if cnt >= kmax or gross + w > gmax + 1e-12:
                out[t, j] = 1e-300  # mark as considered (no entry)
                continue
            pos[j] = 1; ent[j] = close[t, j]; ebar[j] = t; ehs[j] = hs; wp[j] = side*w
            gross += w; cnt += 1
            out[t, j] = wp[j]
        for j in range(m):
            if pos[j] != 0: out[t, j] = wp[j]
            elif out[t, j] == 1e-300: out[t, j] = 0.0
    return out

def zscores(bars, Ls, sig_win=2016):
    lc, r, sig = feats(bars, sig_win)
    Zs = [(lc.diff(L)/(sig*np.sqrt(L))).to_numpy(float) for L in Ls]
    return Zs, sig.to_numpy(float)

def port_weights(bars, Ls=(24,), thr=4.0, T=48, tp=0.0, sl=0.0, cool=None, w0=0.5, volw=0.0, gmax=3.0, kmax=6,
                 long=True, short=False, sig_win=2016, hL=None, Zc=None):
    if Zc is None: Zc = zscores(bars, Ls, sig_win)
    Zs, sg = Zc
    Zmin = np.fmin.reduce(Zs) if len(Zs)>1 else Zs[0]   # most negative (any-L trigger)
    Zmax = np.fmax.reduce(Zs) if len(Zs)>1 else Zs[0]
    close = bars.close.to_numpy(float); valid = bars.valid.to_numpy(bool)
    cool = T if cool is None else cool
    hL = hL or max(Ls)
    W = np.zeros(close.shape)
    if long: W += _port_sm(Zmin, close, sg, valid, thr, T, tp, sl, cool, w0, volw, hL, gmax, kmax, 1.0)
    if short: W += _port_sm(-Zmax, close, sg, valid, thr, T, tp, sl, cool, w0, volw, hL, gmax, kmax, -1.0)
    return pd.DataFrame(W, index=bars.index, columns=bars.coins)

W0 = pd.Timestamp("2020-01-01", tz="UTC")
def scored(w, bars, start="2020-01-01", end="2023-01-01", fee=0.001, tag="", verbose=True, yearly=True):
    start=pd.Timestamp(start,tz="UTC"); end=pd.Timestamp(end,tz="UTC")
    s = scale_for_dd(w, bars, start=start, end=end, fee=fee)
    res = backtest(w, bars, start=start, end=end, fee=fee, scale=s)
    m = res.metrics()
    if verbose:
        print(f"{tag} s={s:.2f} cagr={m['cagr']*100:.0f}% dd={m['max_dd']*100:.0f}% CALMAR={m['calmar']:.2f} tr/wk={m['trades_per_week']:.1f} win={m['win_rate']:.2f} avg={m['avg_trade_ret']*1e4:.0f}bp pf={m['profit_factor']:.2f} "
              + (" ".join(f"{k}:{v*100:.0f}%" for k,v in m['per_year'].items()) if yearly else ""))
    return s, res, m

def zscores2(bars, Ls, sig_win=2016):
    lc, r, sig = feats(bars, sig_win)
    R = [lc.diff(L).to_numpy(float) for L in Ls]
    Zs = [R[i]/(sig.to_numpy(float)*np.sqrt(L)) for i,L in enumerate(Ls)]
    return Zs, R, sig.to_numpy(float)

def port2(bars, Zc, Ls, Lsel, thr=4.0, D=0.08, T=48, w0=0.5, gmax=1.5, kmax=6, cool=None, volw=0.0, hL=None):
    Zs, R, sg = Zc
    i = Ls.index(Lsel)
    Z = np.where(R[i] <= -D, Zs[i], np.nan)
    close = bars.close.to_numpy(float); valid = bars.valid.to_numpy(bool)
    W = _port_sm(Z, close, sg, valid, thr, T, 0.0, 0.0, T if cool is None else cool, w0, volw, hL or Lsel, gmax, kmax, 1.0)
    return pd.DataFrame(W, index=bars.index, columns=bars.coins)

def port3(bars, Zc, Ls, Lsel, thr=4.0, D=0.08, T=48, w0=0.5, gmax=1.5, kmax=6, cool=None, coins=("sol","xrp","ada","doge"),
          mkt_thr=None, mkt_mode="btc"):
    Zs, R, sg = Zc
    i = Ls.index(Lsel)
    Z = np.where(R[i] <= -D, Zs[i], np.nan)
    cols = list(bars.coins)
    for j,c in enumerate(cols):
        if c not in coins: Z[:,j] = np.nan
    if mkt_thr is not None:
        if mkt_mode == "btc":
            m = Zs[i][:, cols.index("btc")]
        else:
            m = np.nanmean(Zs[i], axis=1)
        ok = (m < -mkt_thr)
        Z = np.where(ok[:,None], Z, np.nan)
    close = bars.close.to_numpy(float); valid = bars.valid.to_numpy(bool)
    W = _port_sm(Z, close, sg, valid, thr, T, 0.0, 0.0, T if cool is None else cool, w0, 0.0, Lsel, gmax, kmax, 1.0)
    return pd.DataFrame(W, index=bars.index, columns=bars.coins)

def sleeves3(bars, Zc, Ls, specs, w0=0.4, gmax=1.2, coins=("sol","xrp","ada","doge")):
    W=None
    for (L,thr,D,T) in specs:
        w=port3(bars,Zc,Ls,L,thr=thr,D=D,T=T,w0=w0,gmax=gmax,coins=coins)
        W = w if W is None else W+w
    return W

def event_to_5m(bars, htf, df_bool):
    """boolean frame on HTF index -> frame on 5m grid, True only on the 5m row whose close = HTF bar close."""
    s = df_bool.copy().astype(float)
    s.index = s.index + htf.bar_len - pd.Timedelta("5min")
    return s.reindex(bars.index)

def wick_weights(bars, tf="1h", wick=0.03, dn_n=4, dn=0.05, T=36, w0=0.4, gmax=1.2, kmax=6, coins=("sol","xrp","ada","doge"), cool=None, sigz=None):
    d = bars.resample(tf)
    c, o, l = d.close, d.open, d.low
    wk = (np.minimum(o, c) - l) / c
    ret = np.log(c).diff(dn_n)
    ev = (wk > wick) & (ret < -dn)
    ev = ev & (c.notna())
    E = event_to_5m(bars, d, ev).to_numpy(float)
    Z = np.where(E == 1.0, -10.0, np.nan)
    cols = list(bars.coins)
    for j, cc in enumerate(cols):
        if cc not in coins: Z[:, j] = np.nan
    sg = (np.log(bars.close).diff().rolling(2016, min_periods=1000).std()).to_numpy(float)
    W = _port_sm(Z, bars.close.to_numpy(float), sg, bars.valid.to_numpy(bool), 1.0, T, 0., 0., T if cool is None else cool, w0, 0., 12, gmax, kmax, 1.0)
    return pd.DataFrame(W, index=bars.index, columns=bars.coins)
