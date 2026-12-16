"""REVERT primary: alt flush-bounce. Buy SOL/XRP/ADA/DOGE after a large, abnormal, fast drop; hold a few hours; exit on a time stop."""
import numpy as np
import pandas as pd
from numba import njit

NAME = "revert-flush-bounce"
DESCRIPTION = ("Long-only liquidation-flush fade on SOL/XRP/ADA/DOGE. Four sleeves (1h/2h/4h/6h look-backs): enter at the 5m close "
               "when the drop over the window is >= 6-10% AND >= 4 weekly-5m-sigmas; hold 3-4h (time stop only). BTC/ETH excluded.")
REBALANCE = None

COINS = ("sol", "xrp", "ada", "doge")
SIG_WIN = 2016          # 1 week of 5m bars
THR = 4.0               # z-score of the drop (drop / (sigma_5m * sqrt(L)))
# (look-back bars, min drop, hold bars)
SLEEVES = ((12, 0.06, 36), (24, 0.08, 48), (48, 0.09, 48), (72, 0.10, 48))
W0 = 0.3                # raw weight per sleeve per coin (the organizer rescales the whole entry)


@njit
def _sleeve(z, ret, close, valid, thr, drop, hold, w0):
    n = len(z)
    out = np.zeros(n)
    inpos = False
    ebar = -1
    lastex = -10 ** 9
    for t in range(n):
        if inpos:
            if t - ebar >= hold and valid[t]:
                inpos = False
                lastex = t
            else:
                out[t] = w0
                continue
        if (not inpos) and valid[t] and (t - lastex >= hold):
            zt = z[t]
            if zt == zt and zt < -thr and ret[t] <= -drop:
                inpos = True
                ebar = t
                out[t] = w0
    return out


def make_weights(bars):
    close = bars.close
    lc = np.log(close)
    sig = lc.diff().rolling(SIG_WIN, min_periods=SIG_WIN // 2).std()
    valid = bars.valid.to_numpy(bool)
    cl = close.to_numpy(float)
    cols = list(bars.coins)
    W = np.zeros(cl.shape)
    for L, drop, hold in SLEEVES:
        r = lc.diff(L)
        z = (r / (sig * np.sqrt(L))).to_numpy(float)
        rr = r.to_numpy(float)
        for j, c in enumerate(cols):
            if c in COINS:
                W[:, j] += _sleeve(z[:, j], rr[:, j], cl[:, j], valid[:, j], THR, drop, hold, W0)
    return pd.DataFrame(W, index=bars.index, columns=cols)
