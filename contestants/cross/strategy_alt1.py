"""CROSS alt1: slower, cheaper version of the ratio trend (4 lookbacks 7-45 days, 72h updates)."""
import numpy as np
import pandas as pd
from numba import njit

NAME = "cross-ratio-trend-slow"
DESCRIPTION = ("Trend-follow each alt's ratio to BTC: BTC-beta-residual return over 7-45 days (4 lookbacks, "
               "sign with hysteresis, averaged); equal weight across alts, a BTC leg hedges the net beta. "
               "Slower variant: lookbacks 7-45d, three staggered 72h-update books; exposures re-set daily.")
REBALANCE = "1D"

LOOKBACKS = (168, 336, 720, 1080)      # hours (7d .. 45d)
BETA_WIN = 720                          # hours, rolling beta of alt vs BTC
VOL_WIN = 720                           # hours, rolling vol used to normalise the residual move
HYST = 0.25                             # flip only when |residual| > 0.25 sigma of the lookback window
REB_H = 72                              # each book updates every 72h (epoch-aligned hour close)
PHASES = (0, 24, 48)                    # three staggered books, averaged (removes the update-clock luck)
GROSS = 1.0                             # sum |alt weights| before the BTC hedge leg


@njit
def _hyst(x, band):
    T, K = x.shape
    out = np.zeros((T, K))
    st = np.zeros(K)
    for t in range(T):
        for k in range(K):
            v = x[t, k]
            if v != v:
                st[k] = 0.0
            else:
                if v > band:
                    st[k] = 1.0
                elif v < -band:
                    st[k] = -1.0
                elif st[k] == 0.0:
                    st[k] = 1.0 if v > 0 else -1.0
            out[t, k] = st[k]
    return out


def make_weights(bars):
    d = bars.resample("1h")
    lr = np.log(d.close)
    r1 = lr.diff()
    btc = r1["btc"]
    mp = BETA_WIN // 2
    beta = r1.rolling(BETA_WIN, min_periods=mp).cov(btc).div(btc.rolling(BETA_WIN, min_periods=mp).var(), axis=0)
    vol = r1.rolling(VOL_WIN, min_periods=VOL_WIN // 2).std()
    alts = [c for c in bars.coins if c != "btc"]
    sg = None
    for lb in LOOKBACKS:
        ret = lr.diff(lb)
        res = ret[alts].sub(beta[alts].mul(ret["btc"], axis=0))
        nz = res / (vol[alts] * np.sqrt(lb))
        s = pd.DataFrame(_hyst(nz.to_numpy(dtype=float), HYST), index=res.index, columns=alts).where(res.notna())
        sg = s if sg is None else sg + s
    sg = sg / len(LOOKBACKS)
    n = sg.notna().sum(axis=1)
    tgt = sg.div(n.where(n >= 2), axis=0).fillna(0.0) * GROSS
    tgt["btc"] = -(tgt[alts] * beta[alts]).sum(axis=1).fillna(0.0)
    tgt = tgt[bars.coins]
    hrs = ((d.index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1h")).to_numpy()
    held = 0.0
    for ph in PHASES:
        mask = ((hrs - ph) % REB_H) == (REB_H - 1)
        held = held + tgt[mask].reindex(tgt.index).ffill().fillna(0.0)
    held = held / len(PHASES)
    return d.to_5m(held).fillna(0.0)
