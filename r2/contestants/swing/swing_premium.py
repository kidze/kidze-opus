import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""Shared signal code of the SWING entries (Coinbase-vs-Binance premium flow)."""
import numpy as np
import pandas as pd

WINDOWS = (48, 96, 168, 336)     # hours: memory of the premium's normal level
SMOOTH = (3, 6)                  # hours: EMA smoothing of the z-score
THRESH = (0.5, 1.0)              # z needed to switch side (a member holds its side until the opposite fires)
VOL_DAYS = 14                    # basket volatility look-back, re-set once a day at 00:00 UTC
VOL_TARGET = 0.6                 # annualised basket vol that maps to size 1 (official sizing rescales anyway)
VOL_CLIP = (0.25, 2.0)


def _premium_z(cb, px, win):
    p = np.log(cb) - np.log(px)
    m = p.ewm(span=win, min_periods=win // 2).mean()
    s = (p - m).ewm(span=win, min_periods=win // 2).std()
    return (p - m) / s


def signal(h, windows=WINDOWS, smooth=SMOOTH, thresh=THRESH):
    """Ensemble side in [-1, 1] on the hourly grid (known at each hour's close)."""
    close, ext = h.close, h.ext
    members = []
    for win in windows:
        zb = _premium_z(ext["cb_btc"], close["btc"], win)
        ze = _premium_z(ext["cb_eth"], close["eth"], win)
        z = pd.concat([zb, ze], axis=1).mean(axis=1, skipna=False)
        for sm in smooth:
            zz = z.ewm(span=sm, min_periods=1).mean()
            for thr in thresh:
                side = pd.Series(np.where(zz > thr, 1.0, np.where(zz < -thr, -1.0, np.nan)), index=z.index)
                members.append(side.ffill().fillna(0.0))
    return sum(members) / len(members)


def vol_scale(h, coins, days=VOL_DAYS):
    """Size multiplier from the basket's past volatility, re-set once a day (hour closing 00:00 UTC)."""
    r = np.log(h.close[list(coins)]).diff()
    bvol = r.mean(axis=1).rolling(24 * days, min_periods=24 * 3).std() * np.sqrt(24 * 365)
    daily = bvol[bvol.index.hour == 23].reindex(bvol.index).ffill()
    return (VOL_TARGET / daily).clip(*VOL_CLIP).round(1).fillna(VOL_CLIP[0])
