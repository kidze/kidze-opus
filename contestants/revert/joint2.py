import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from numba import njit

@njit
def _joint2(Z, R, WV, close, valid, thr, drops, holds, gcap, ccap, order):
    S, n, m = Z.shape
    out = np.zeros((n, m))
    inpos = np.zeros((S, m), np.bool_)
    ebar = np.zeros((S, m), np.int64)
    wcur = np.zeros((S, m))
    lastex = np.full((S, m), -10**9)
    for t in range(n):
        for s in range(S):
            for j in range(m):
                if inpos[s, j] and t - ebar[s, j] >= holds[s] and valid[t, j]:
                    inpos[s, j] = False
                    lastex[s, j] = t
        gtot = 0.0
        ctot = np.zeros(m)
        for s in range(S):
            for j in range(m):
                if inpos[s, j]:
                    gtot += wcur[s, j]; ctot[j] += wcur[s, j]
        # candidates ordered by sleeve then by deepest z (simple: sleeve order, coin order)
        for s in range(S):
            for jj in range(m):
                j = order[jj]
                if (not inpos[s, j]) and valid[t, j] and t - lastex[s, j] >= holds[s]:
                    zt = Z[s, t, j]
                    if zt == zt and zt < -thr and R[s, t, j] <= -drops[s]:
                        w = WV[t, j]
                        if w == w and gtot + w <= gcap + 1e-9 and ctot[j] + w <= ccap + 1e-9:
                            inpos[s, j] = True; ebar[s, j] = t; wcur[s, j] = w
                            gtot += w; ctot[j] += w
        for s in range(S):
            for j in range(m):
                if inpos[s, j]:
                    out[t, j] += wcur[s, j]
    return out

def joint2(bars, sleeves, thr=4.0, w0=0.3, coins=("sol","xrp","ada","doge"), sig_win=2016, vol_win=4032, ref=0.0029, clip=(0.5,2.0), gcap=99., ccap=99.):
    lc = np.log(bars.close); r5 = lc.diff()
    sig = r5.rolling(sig_win, min_periods=sig_win//2).std()
    sigw = r5.rolling(vol_win, min_periods=vol_win//2).std()
    WV = (w0*(ref/sigw).clip(*clip)).to_numpy(float)
    cols = list(bars.coins); S=len(sleeves)
    Z = np.full((S,len(bars),len(cols)), np.nan); R = np.zeros_like(Z)
    for i,(L,D,T) in enumerate(sleeves):
        r = lc.diff(L); z=(r/(sig*np.sqrt(L))).to_numpy(float); rr=r.to_numpy(float)
        for j,c in enumerate(cols):
            if c in coins: Z[i,:,j]=z[:,j]; R[i,:,j]=rr[:,j]
    drops=np.array([d for _,d,_ in sleeves]); holds=np.array([h for *_,h in sleeves],dtype=np.int64)
    order=np.arange(len(cols))
    W=_joint2(Z,R,WV,bars.close.to_numpy(float),bars.valid.to_numpy(bool),thr,drops,holds,gcap,ccap,order)
    return pd.DataFrame(W,index=bars.index,columns=cols)
