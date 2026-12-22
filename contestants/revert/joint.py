import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from numba import njit

@njit
def _joint(Z, R, close, valid, thr, drops, holds, w0, lock_ret, lock_bars, gcap, ccap):
    # Z,R: (S, n, m) ; sleeves S
    S, n, m = Z.shape
    out = np.zeros((n, m))
    inpos = np.zeros((S, m), np.bool_)
    ebar = np.zeros((S, m), np.int64)
    eprice = np.zeros((S, m))
    lastex = np.full((S, m), -10**9)
    lock_until = -1
    for t in range(n):
        for s in range(S):
            for j in range(m):
                if inpos[s, j] and t - ebar[s, j] >= holds[s] and valid[t, j]:
                    inpos[s, j] = False
                    lastex[s, j] = t
                    ret = close[t, j] / eprice[s, j] - 1.0
                    if lock_ret > 0 and ret <= -lock_ret:
                        lock_until = max(lock_until, t + lock_bars)
        gtot = 0.0
        ctot = np.zeros(m)
        for s in range(S):
            for j in range(m):
                if inpos[s, j]:
                    gtot += w0; ctot[j] += w0
        for s in range(S):
            for j in range(m):
                if (not inpos[s, j]) and valid[t, j] and t - lastex[s, j] >= holds[s] and t >= lock_until and gtot + w0 <= gcap + 1e-9 and ctot[j] + w0 <= ccap + 1e-9:
                    zt = Z[s, t, j]
                    if zt == zt and zt < -thr and R[s, t, j] <= -drops[s]:
                        inpos[s, j] = True; ebar[s, j] = t; eprice[s, j] = close[t, j]; gtot += w0; ctot[j] += w0
        for s in range(S):
            for j in range(m):
                if inpos[s, j]:
                    out[t, j] += w0
    return out

def joint_weights(bars, sleeves, thr=4.0, w0=0.3, coins=("sol","xrp","ada","doge"), lock_ret=0.0, lock_bars=288, sig_win=2016, gcap=99.0, ccap=99.0):
    close = bars.close; lc = np.log(close)
    sig = lc.diff().rolling(sig_win, min_periods=sig_win//2).std()
    cols = list(bars.coins)
    S = len(sleeves)
    Z = np.full((S, len(close), len(cols)), np.nan); R = np.zeros_like(Z)
    for i,(L,D,T) in enumerate(sleeves):
        r = lc.diff(L)
        z = (r/(sig*np.sqrt(L))).to_numpy(float)
        for j,c in enumerate(cols):
            if c in coins:
                Z[i,:,j] = z[:,j]; R[i,:,j] = r.to_numpy(float)[:,j]
    drops = np.array([d for _,d,_ in sleeves]); holds = np.array([h for _,_,h in sleeves], dtype=np.int64)
    W = _joint(Z, R, close.to_numpy(float), bars.valid.to_numpy(bool), thr, drops, holds, w0, lock_ret, lock_bars, gcap, ccap)
    return pd.DataFrame(W, index=bars.index, columns=cols)
