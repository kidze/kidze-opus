"""Shared builder for the CLOCK entries (only numpy/pandas). All signals use bars closed at or before the
decision hour; weights are expressed on the hourly grid and mapped to 5m by HTF.to_5m (visible after close)."""
import numpy as np
import pandas as pd

ALTS = ("ada", "doge", "xrp", "sol")


def _hold(sig, entry_hours, Ln):
    """sig (hourly, decided at the close of that hour). Value at an entry hour is held for Ln hours."""
    m = np.asarray(sig.index.hour.isin(entry_hours))
    cond = pd.DataFrame(np.repeat(m[:, None], sig.shape[1], 1), index=sig.index, columns=sig.columns)
    e = sig.fillna(0.0).where(cond)
    return e.ffill(limit=Ln - 1).fillna(0.0)


def _prep(bars, vw):
    d = bars.resample("1h")
    ok = d.nvalid >= 11                                    # >=11 of 12 real 5m bars in the hour
    lr = np.log(d.close / d.close.shift(1)).where(ok & ok.shift(1, fill_value=False))
    vol = lr.rolling(vw, min_periods=vw // 2).std()        # trailing 30-day hourly vol (valid hours only)
    return d, ok, lr, vol


def _z(d, ok, vol, Lp):
    okp = ok.rolling(Lp).min().fillna(0).astype(bool)
    return (np.log(d.close / d.close.shift(Lp)) / (vol * np.sqrt(Lp))).where(okp)


def night_book(bars, coins=ALTS, Es=(15, 16, 17, 18, 19, 20, 21, 22), Lps=(8, 10, 12, 14), Ln=10, A=0.04, thr=1.0,
               vw=720, weekdays=(0, 1, 2, 3, 4), size_cap=None):
    """Evening/overnight continuation: a move over the last Lp hours (8..14, i.e. since the London/US session)
    that is big in absolute terms (>= 4% x sqrt(Lp/12)) AND >= 1 sigma of the coin's own trailing vol is
    followed in its direction for the next 10h (the Asian night). Mon-Fri entries, eight staggered hourly entries
    (15..22 UTC), each coin 1/n_coins. size_cap=None: size 1; size_cap=c: size = min(z, c) (z>=thr)."""
    d, ok, lr, vol = _prep(bars, vw)
    S = 0
    for Lp in Lps:
        okp = ok.rolling(Lp).min().fillna(0).astype(bool)
        r = np.log(d.close / d.close.shift(Lp)).where(okp)
        big = (r.abs() > A * np.sqrt(Lp / 12.0)) & (r.abs() / (vol * np.sqrt(Lp)) > thr)
        mag = 1.0 if size_cap is None else (r.abs() / (vol * np.sqrt(Lp))).clip(upper=size_cap)  # conviction: size = min(z, cap)
        S = S + np.sign(r) * big * mag / len(Lps)
    day_ok = np.asarray(S.index.dayofweek.isin(weekdays))
    s = S.fillna(0.0).mul(day_ok, axis=0)
    cols = [c for c in d.close.columns if c in coins]
    s = s[cols].reindex(columns=d.close.columns).fillna(0.0)
    W = 0
    for E in Es:
        W = W + _hold(s, [E], Ln) / len(Es)
    return W / len(cols), d, lr


def midnight_book(bars, coins=("btc", "eth", "sol", "xrp", "ada", "doge"), Es=(23, 0), Lps=(2, 3), Ln=12,
                  thr=1.25, vw=720):
    """Fade the last 2-3h move into the 00:00 UTC daily close / funding settlement for 12h."""
    d, ok, lr, vol = _prep(bars, vw)
    S = 0
    for Lp in Lps:
        z = _z(d, ok, vol, Lp)
        S = S - np.sign(z) * (z.abs() > thr) / len(Lps)
    s = S.fillna(0.0)
    cols = [c for c in d.close.columns if c in coins]
    s = s[cols].reindex(columns=d.close.columns).fillna(0.0)
    W = 0
    for E in Es:
        W = W + _hold(s, [E], Ln) / len(Es)
    return W / len(cols), d, lr


def self_pause(W, lr, fee=0.001, N_days=365):
    """The video's rule, causal: trade a setup only while its own trailing N-day PAPER P&L (price P&L of the
    unpaused weights minus fee*turnover, known at the hour close) is positive. Trades until N/2 days of history."""
    pos = W.shift(1).fillna(0.0)
    net = (pos * lr.fillna(0.0)).sum(axis=1) - fee * (W - W.shift(1).fillna(0.0)).abs().sum(axis=1)
    roll = net.rolling(N_days * 24, min_periods=N_days * 12).sum()
    gate = (roll > 0).astype(float)
    gate[roll.isna()] = 1.0
    return gate


def to_5m_weights(bars, d, W):
    return d.to_5m(W).reindex(bars.index).fillna(0.0)
