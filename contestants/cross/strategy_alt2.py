"""CROSS alt2: 70% ratio trend + 30% beta-hedged cross-sectional residual momentum (diversified blend)."""
import numpy as np
import pandas as pd
from numba import njit

NAME = "cross-ratio-plus-xsmom"
DESCRIPTION = ("70% ratio trend (alt-vs-BTC residual trend, see primary) + 30% market-neutral cross-sectional "
               "momentum on BTC-residual returns (14-30d z-scores, long strongest alts / short weakest, BTC beta hedge).")
REBALANCE = "1D"

LOOKBACKS = (168, 240, 336, 480, 720)   # hours (7d .. 30d)
BETA_WIN = 720                          # hours, rolling beta of alt vs BTC
VOL_WIN = 720                           # hours, rolling vol used to normalise the residual move
HYST = 0.25                             # flip only when |residual| > 0.25 sigma of the lookback window
REB_H = 48                              # each book updates every 48h (epoch-aligned hour close)
PHASES = (0, 12, 24, 36)                # four staggered books, averaged (removes the update-clock luck)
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


def _ratio(bars):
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


XS_LBS = (168, 336, 720)
XS_REB = 48
XS_PHASES = (0, 24)
XS_THR = 0.3          # switch to a fresh target only if the book moved by more than 0.3 (sum |dw|)
W_RATIO = 0.7
W_XS = 0.3


def _xs(bars):
    d = bars.resample("1h")
    lr = np.log(d.close)
    coins = bars.coins
    alts = [c for c in coins if c != "btc"]
    r1 = lr.diff()
    btc = r1["btc"]
    mp = BETA_WIN // 2
    beta = r1.rolling(BETA_WIN, min_periods=mp).cov(btc).div(btc.rolling(BETA_WIN, min_periods=mp).var(), axis=0)
    zs = []
    for lb in XS_LBS:
        ret = lr.diff(lb)
        ret = ret.sub(beta.mul(ret["btc"], axis=0))
        ret["btc"] = np.nan
        zs.append(ret.sub(ret.mean(axis=1), axis=0).div(ret.std(axis=1), axis=0).clip(-2.0, 2.0))
    z = sum(zs) / len(zs)
    n = z.notna().sum(axis=1)
    z = z.sub(z.mean(axis=1), axis=0)
    z = z.div(z.abs().sum(axis=1), axis=0)
    z = z.fillna(0.0).mul((n >= 3).astype(float), axis=0)
    z["btc"] = -(z[alts] * beta[alts]).sum(axis=1).fillna(0.0)
    T = z[coins].to_numpy()
    hrs = ((d.index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1h")).to_numpy()
    acc = np.zeros_like(T)
    for ph in XS_PHASES:
        mask = ((hrs - ph) % XS_REB) == (XS_REB - 1)
        out = np.zeros_like(T)
        cur = np.zeros(T.shape[1])
        for i in range(len(T)):
            if mask[i] and np.abs(T[i] - cur).sum() > XS_THR:
                cur = T[i].copy()
            out[i] = cur
        acc += out
    held = pd.DataFrame(acc / len(XS_PHASES), index=z.index, columns=coins)
    return d.to_5m(held).fillna(0.0)


def make_weights(bars):
    return W_RATIO * _ratio(bars) + W_XS * _xs(bars)
