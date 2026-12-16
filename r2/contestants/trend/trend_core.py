import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""Shared core of the TREND entries (pure function of the bars it is given; no file reads, no randomness).

Per coin and per clock (4h, 6h, 8h, 12h bars):
  score  = mean over L in (10, 20, 40) days of sign(close / SMA_L - 1)          in {-1, -1/3, 1/3, 1}
  alt longs need BTC's own score > 0 on the same clock (alts follow BTC; avoids alt bull traps)
  shorts are multiplied by SHORT_MULT, and dropped while the coin's 3-day mean funding rate is
         below FUND_SHORT_MIN (shorts are crowded / paying when funding is negative -> squeeze risk)
  size   = score * 2% / (20-day daily vol of the coin) / 6
The four clocks are averaged (removes bar-phase luck). Weights are updated at the 4h..12h closes and
re-set to target once a day (REBALANCE = "1D")."""
import numpy as np

TFS = {"4h": 6, "6h": 4, "8h": 3, "12h": 2}   # bars per day
LOOKS_DAYS = (10, 20, 40)
VOL_DAYS = 20
FUND_DAYS = 3        # short filter reads the mean of the last 3 days of the settled-funding series
RISK_UNIT = 0.02


def _one(bars, tf, m, short_mult, fund_short_min):
    d = bars.resample(tf)
    c = d.close
    sig = 0.0
    for L in LOOKS_DAYS:
        n = L * m
        sig = sig + np.sign(c / c.rolling(n, min_periods=n).mean() - 1.0).fillna(0.0)
    sig = sig / len(LOOKS_DAYS)
    if "btc" in sig.columns:
        btc_up = (sig["btc"] > 0).astype(float)
        alts = [x for x in sig.columns if x != "btc"]
        a = sig[alts]
        sig[alts] = a.where(a <= 0, a.mul(btc_up, axis=0))
    sig = sig.where(sig > 0, sig * short_mult)
    if fund_short_min is not None:
        f = d.funding_rate.reindex(columns=sig.columns).rolling(int(round(FUND_DAYS * m)), min_periods=1).mean()
        sig = sig.where(~((sig < 0) & (f < fund_short_min)), 0.0)
    n = VOL_DAYS * m
    vol = np.log(c).diff().rolling(n, min_periods=n).std() * np.sqrt(m)
    w = (sig * (RISK_UNIT / vol)).replace([np.inf, -np.inf], np.nan).fillna(0.0) / 6.0
    return d.to_5m(w)


def trend_weights(bars, short_mult=0.5, fund_short_min=0.00005):
    ws = [_one(bars, tf, m, short_mult, fund_short_min).reindex(bars.index).fillna(0.0) for tf, m in TFS.items()]
    w = sum(ws) / len(ws)
    return w.round(4).reindex(columns=bars.close.columns).fillna(0.0)
