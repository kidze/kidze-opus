TEMPLATE = '''"""{DOC}"""
import numpy as np
import pandas as pd
from numba import njit

NAME = "{NAME}"
DESCRIPTION = ("{DESC}")
REBALANCE = None

COINS = ("sol", "xrp", "ada", "doge")
SIG_WIN = 2016          # 1 week of 5m bars: scale of the z-score
VOL_WIN = 4032          # 2 weeks: sizing volatility
THR = {THR}               # z-score of the drop = drop / (sigma_5m * sqrt(L))
# (look-back bars, min drop, hold bars): enter at the 5m close when the log-drop over the look-back is >= min drop AND z < -THR
SLEEVES = {SLEEVES}
W0 = 0.3                # raw weight per sleeve per coin at the reference vol (the organizer rescales the whole entry)
REF = 0.0029            # reference 5m return vol (median of the alts over dev data), a frozen constant
CLIP = (0.5, 2.0)       # bounds of the inverse-vol multiplier
GCAP = 3.0              # cap on the sum of raw weights (position slots at W0 = 10) so stacked sleeves cannot pile up
CCAP = 0.9              # cap per coin


@njit
def _run(Z, R, WV, valid, thr, drops, holds, gcap, ccap):
    S, n, m = Z.shape
    out = np.zeros((n, m))
    inpos = np.zeros((S, m), np.bool_)
    ebar = np.zeros((S, m), np.int64)
    wcur = np.zeros((S, m))
    lastex = np.full((S, m), -10 ** 9)
    ctot = np.zeros(m)
    for t in range(n):
        gtot = 0.0
        for j in range(m):
            ctot[j] = 0.0
        for s in range(S):
            for j in range(m):
                if inpos[s, j] and t - ebar[s, j] >= holds[s] and valid[t, j]:
                    inpos[s, j] = False
                    lastex[s, j] = t
                if inpos[s, j]:
                    gtot += wcur[s, j]
                    ctot[j] += wcur[s, j]
        for s in range(S):
            for j in range(m):
                if (not inpos[s, j]) and valid[t, j] and t - lastex[s, j] >= holds[s]:
                    zt = Z[s, t, j]
                    if zt == zt and zt < -thr and R[s, t, j] <= -drops[s]:
                        w = WV[t, j]
                        if w == w and gtot + w <= gcap + 1e-9 and ctot[j] + w <= ccap + 1e-9:
                            inpos[s, j] = True
                            ebar[s, j] = t
                            wcur[s, j] = w
                            gtot += w
                            ctot[j] += w
        for s in range(S):
            for j in range(m):
                if inpos[s, j]:
                    out[t, j] += wcur[s, j]
    return out


def make_weights(bars):
    lc = np.log(bars.close)
    r5 = lc.diff()
    sig = r5.rolling(SIG_WIN, min_periods=SIG_WIN // 2).std()
    sigw = r5.rolling(VOL_WIN, min_periods=VOL_WIN // 2).std()
    WV = (W0 * (REF / sigw).clip(CLIP[0], CLIP[1])).to_numpy(float)
    cols = list(bars.coins)
    S = len(SLEEVES)
    Z = np.full((S, len(bars), len(cols)), np.nan)
    R = np.zeros_like(Z)
    for i, (L, drop, hold) in enumerate(SLEEVES):
        r = lc.diff(L)
        z = (r / (sig * np.sqrt(L))).to_numpy(float)
        rr = r.to_numpy(float)
        for j, c in enumerate(cols):
            if c in COINS:
                Z[i, :, j] = z[:, j]
                R[i, :, j] = rr[:, j]
    drops = np.array([d for _, d, _ in SLEEVES])
    holds = np.array([h for _, _, h in SLEEVES], dtype=np.int64)
    W = _run(Z, R, WV, bars.valid.to_numpy(bool), THR, drops, holds, GCAP, CCAP)
    return pd.DataFrame(W, index=bars.index, columns=cols)
'''
specs = {
 "strategy_primary.py": dict(DOC="REVERT primary: alt flush-bounce (liquidation-flush fade) with inverse-vol sizing and exposure caps.",
    NAME="revert-flush-bounce",
    DESC="Long-only liquidation-flush fade on SOL/XRP/ADA/DOGE. Four sleeves (1h/2h/4h/6h look-backs): at the 5m close enter when the drop is >= 6-10% AND >= 4 sigma (1-week 5m vol); size ~ 1/(2-week vol), exposure capped; hold 3-4h, time stop only. BTC/ETH excluded.",
    THR="4.0", SLEEVES="((12, 0.06, 36), (24, 0.08, 48), (48, 0.09, 48), (72, 0.10, 48))"),
 "strategy_alt1.py": dict(DOC="REVERT alt1: faster, shorter-hold version of the flush bounce (30m-2h look-backs, 1.5-2.5h holds).",
    NAME="revert-flush-fast",
    DESC="Fast flush fade on SOL/XRP/ADA/DOGE: three sleeves (30m/1h/2h look-backs), drop >= 4.5-6.5% and >= 4.5 sigma, size ~ 1/vol, capped, hold 1.5-2.5h. More trades, more cost/latency sensitive.",
    THR="4.5", SLEEVES="((6, 0.045, 18), (12, 0.055, 24), (24, 0.065, 30))"),
 "strategy_alt2.py": dict(DOC="REVERT alt2: deep-flush version (only very large drops, z >= 5, 4-6h holds, ~0.7 trades/week).",
    NAME="revert-flush-deep",
    DESC="Deep-flush fade on SOL/XRP/ADA/DOGE: sleeves (2h/4h/6h/12h look-backs), drop >= 9-14% and >= 5 sigma, size ~ 1/vol, capped, hold 4-6h. Few trades, cost-robust.",
    THR="5.0", SLEEVES="((24, 0.09, 48), (48, 0.11, 60), (72, 0.12, 72), (144, 0.14, 72))"),
}
for fn, kw in specs.items():
    open(fn, "w").write(TEMPLATE.format(**kw))
