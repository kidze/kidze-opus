"""Core 'night continuation' builder shared by research scripts and entry files."""
import numpy as np, pandas as pd

def hold_from_entries(sig, entry_hours, Ln):
    m = np.asarray(sig.index.hour.isin(entry_hours))
    cond = pd.DataFrame(np.repeat(m[:, None], sig.shape[1], 1), index=sig.index, columns=sig.columns)
    e = sig.fillna(0.0).where(cond)
    return e.ffill(limit=Ln - 1).fillna(0.0)

def night_weights_hourly(bars, coins=("ada", "doge", "xrp", "sol"), Es=(17, 18, 19, 20, 21, 22),
                         Lps=(8, 12), Ln=10, thr=1.0, vw=720, a=None, b=None):
    d = bars.resample("1h")
    ok = d.nvalid >= 11
    lr = np.log(d.close / d.close.shift(1)).where(ok & ok.shift(1, fill_value=False))
    vol = lr.rolling(vw, min_periods=vw // 2).std()
    S = 0
    for Lp in Lps:
        okp = ok.rolling(Lp).min().fillna(0).astype(bool)
        z = np.log(d.close / d.close.shift(Lp)) / (vol * np.sqrt(Lp))
        z = z.where(okp)
        if a is None:
            s = np.sign(z) * (z.abs() > thr)
        else:
            s = np.sign(z) * (z.abs() - a).clip(lower=0, upper=b)
        S = S + s / len(Lps)
    s = S.fillna(0.0)
    cols = [c for c in d.close.columns if c in coins]
    s = s[cols].reindex(columns=d.close.columns).fillna(0.0)
    W = 0
    for E in Es:
        W = W + hold_from_entries(s, [E], Ln) / len(Es)
    return W / len(cols), d, lr

def paper_gate(W, lr, fee=0.001, N_days=180, min_hist_days=None):
    """Causal self-pause: gate=1 while trailing N-day paper P&L (net of 2*fee turnover) of W is > 0.
    W[h] = weight decided at close of hour h, held over hour h+1."""
    pos = W.shift(1).fillna(0.0)                   # position held over hour h
    gross = (pos * lr.fillna(0.0)).sum(axis=1)
    turn = (W - W.shift(1).fillna(0.0)).abs().sum(axis=1)
    net = gross - fee * turn
    roll = net.rolling(N_days * 24, min_periods=N_days * 12).sum()
    gate = (roll > 0).astype(float)
    gate[roll.isna()] = 1.0                        # not enough history yet: trade
    return gate, roll

def midnight_weights_hourly(bars, coins=("btc", "eth", "sol", "xrp", "ada", "doge"), Es=(23, 0),
                            Lps=(2, 3), Ln=12, thr=1.25, vw=720):
    """Fade the last 2-3h move into the 00:00 UTC daily close / funding settlement for Ln hours."""
    d = bars.resample("1h")
    ok = d.nvalid >= 11
    lr = np.log(d.close / d.close.shift(1)).where(ok & ok.shift(1, fill_value=False))
    vol = lr.rolling(vw, min_periods=vw // 2).std()
    S = 0
    for Lp in Lps:
        okp = ok.rolling(Lp).min().fillna(0).astype(bool)
        z = (np.log(d.close / d.close.shift(Lp)) / (vol * np.sqrt(Lp))).where(okp)
        S = S - np.sign(z) * (z.abs() > thr) / len(Lps)
    s = S.fillna(0.0)
    cols = [c for c in d.close.columns if c in coins]
    s = s[cols].reindex(columns=d.close.columns).fillna(0.0)
    W = 0
    for E in Es:
        W = W + hold_from_entries(s, [E], Ln) / len(Es)
    return W / len(cols), d, lr
