"""Account simulator. ONE account, marked on every 5-minute close.

Rules (the SPEC in plain words; tests/test_engine.py proves them by hand):
1. weights[t, coin] = target position as a fraction of account value (NAV), signed (+long / -short),
   decided at the close of bar t. NaN means 0 (flat).
2. At each close the engine first marks the account (NAV = cash + sum(contracts * close)), then
   charges funding on the position held over that bar (Binance rule: payment = contracts * price *
   rate, longs pay when the rate is positive), then trades.
3. A coin is traded at a close only when its effective target weight differs from the last one it
   implemented (or on a forced re-size time when `rebalance` is set). The new contracts are
   target * NAV / close, where NAV is the account value at that close after funding and before any
   trade. The fill price is that close.
4. Fee: fee_rate * |traded contracts| * price on every fill (10 bps per side by default).
5. A coin whose bar is missing (valid=False) cannot trade; its order waits for the next real bar.
   Before listing the coin is not tradable and any weight there is ignored (and counted).
6. If the sum of |target weights| exceeds max_gross, all targets at that close are scaled down to it.
7. If NAV reaches 0 the account is dead: flat and 0 for the rest of the period.
8. The account opens at `start` (a bar open time) with `capital` in cash and immediately takes the
   targets decided at the close of the bar before `start`. It ends at the close of the last bar
   that closes on or before `end`. Positions still open are marked at that close (no exit fee).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from numba import njit

from .config import BAR, DEV_START, FEE_PER_SIDE, FULL_DIR, G1_DD, H, MAX_GROSS, START_CAPITAL
from .data import Bars, _funding_matrix


@njit(cache=True)
def _simulate(close, valid, w, fund, force, k0, k1, cap0, fee, max_gross):
    n, m = close.shape
    nw = k1 - k0 + 1
    nav = np.zeros(nw + 1)
    pos = np.zeros((nw, m))
    fpaid = np.zeros((nw, m))
    gross = np.zeros(nw)
    # Upper bound on the number of fills: between two fills of one coin there is at least one close
    # where some weight changed, a coin got listed, or a forced re-size fell. Each such close adds m.
    cap_tr = m
    for k in range(k0 - 1, k1):
        changed = force[k] or k == k0 - 1
        if not changed:
            for c in range(m):
                if w[k, c] != w[k - 1, c] or ((close[k, c] != close[k, c]) != (close[k - 1, c] != close[k - 1, c])):
                    changed = True
                    break
        if changed:
            cap_tr += m
    tr_k = np.zeros(cap_tr, np.int64)
    tr_c = np.zeros(cap_tr, np.int64)
    tr_dq = np.zeros(cap_tr)
    tr_px = np.zeros(cap_tr)
    tr_fee = np.zeros(cap_tr)
    ntr = 0
    q = np.zeros(m)
    tgt = np.zeros(m)
    eff = np.zeros(m)
    cash = cap0
    nav[0] = cap0
    blown = False
    n_capped = 0
    n_prelist = 0
    n_deferred = 0
    for k in range(k0 - 1, k1 + 1):
        i = k - k0
        if k >= k0:
            for c in range(m):
                pos[i, c] = q[c]
            v = cash
            for c in range(m):
                if q[c] != 0.0:
                    v += q[c] * close[k, c]
            for c in range(m):
                if q[c] != 0.0 and fund[k, c] != 0.0:
                    pay = q[c] * close[k, c] * fund[k, c]
                    cash -= pay
                    v -= pay
                    fpaid[i, c] = pay
            if v <= 0.0:
                blown = True
                for j in range(i, nw):
                    nav[j + 1] = 0.0
                break
            g = 0.0
            for c in range(m):
                if q[c] != 0.0:
                    g += abs(q[c] * close[k, c])
            gross[i] = g / v
        else:
            v = cap0
        if k < k1:
            gw = 0.0
            for c in range(m):
                px = close[k, c]
                if px != px:  # not listed
                    if w[k, c] != 0.0:
                        n_prelist += 1
                    eff[c] = 0.0
                else:
                    eff[c] = w[k, c]
                    gw += abs(w[k, c])
            if gw > max_gross:
                n_capped += 1
                s = max_gross / gw
                for c in range(m):
                    eff[c] = eff[c] * s
            for c in range(m):
                px = close[k, c]
                if px != px:
                    continue
                want = eff[c] != tgt[c] or (force[k] and (eff[c] != 0.0 or q[c] != 0.0))
                if not want:
                    continue
                if not valid[k, c]:
                    n_deferred += 1
                    continue
                newq = eff[c] * v / px
                dq = newq - q[c]
                if dq != 0.0:
                    if ntr >= cap_tr:
                        raise RuntimeError("fill buffer overflow (engine bug)")
                    f = fee * abs(dq) * px
                    cash -= dq * px + f
                    q[c] = newq
                    tr_k[ntr] = k
                    tr_c[ntr] = c
                    tr_dq[ntr] = dq
                    tr_px[ntr] = px
                    tr_fee[ntr] = f
                    ntr += 1
                tgt[c] = eff[c]
        if k >= k0:
            a = cash
            for c in range(m):
                if q[c] != 0.0:
                    a += q[c] * close[k, c]
            nav[i + 1] = a
    return (nav, pos, fpaid, gross, tr_k[:ntr], tr_c[:ntr], tr_dq[:ntr], tr_px[:ntr], tr_fee[:ntr],
            n_capped, n_prelist, n_deferred, blown)


_FUND_CACHE: dict = {}


def _which(bars: Bars) -> str:
    return "full" if bars.index[-1] >= H else "dev"


def funding_for(bars: Bars) -> np.ndarray:
    which = _which(bars)
    if which == "full" and not (FULL_DIR / "MANIFEST.json").exists():
        raise PermissionError("holdout data is sealed")
    key = (which, bars.index[0], bars.index[-1], tuple(bars.coins))
    if key not in _FUND_CACHE:
        _FUND_CACHE.clear()
        _FUND_CACHE[key] = _funding_matrix(bars, which)
    return _FUND_CACHE[key]


def align_weights(weights: pd.DataFrame | pd.Series, bars: Bars) -> pd.DataFrame:
    """Weights on the exact 5m grid and coin columns. A sparse index is held forward until the next
    row; NaN = flat; missing coins = flat."""
    if isinstance(weights, pd.Series):
        weights = weights.to_frame()
    w = weights.reindex(columns=bars.coins)
    if not w.index.equals(bars.index):
        w = w.reindex(bars.index, method="ffill")
    return w.astype("float64").fillna(0.0)


@dataclass
class Result:
    nav: pd.Series                 # index: account open time, then every bar close time
    positions: pd.DataFrame        # contracts held over each bar (index = bar open time)
    funding_paid: pd.DataFrame     # funding paid at each bar close (+ = paid, - = received)
    gross: pd.Series               # gross exposure / NAV over each bar
    fills: pd.DataFrame            # every fill: time (bar close), coin, dq, price, fee
    close: pd.DataFrame            # closes of the window bars (for trade accounting)
    open_px: pd.Series             # close of the bar before the window, per coin
    fee_rate: float
    max_gross: float
    counters: dict = field(default_factory=dict)
    _metrics: dict | None = None

    def metrics(self) -> dict:
        if self._metrics is None:
            from .metrics import compute_metrics

            self._metrics = compute_metrics(self)
        return self._metrics


def backtest(weights, bars: Bars, start=None, end=None, fee: float = FEE_PER_SIDE,
             capital: float = START_CAPITAL, max_gross: float = MAX_GROSS, rebalance: str | None = None,
             funding: bool = True, scale: float = 1.0, funding_matrix=None) -> Result:
    """Simulate the account over [start, end]. Defaults: dev data -> 2020-01-01 to the end of dev;
    full data -> H to the end of data. `scale` multiplies every weight (used for drawdown sizing)."""
    w = align_weights(weights, bars) * float(scale)
    idx = bars.index
    if start is None:
        start = DEV_START if _which(bars) == "dev" else H
    start = pd.Timestamp(start)
    k0 = int(idx.searchsorted(start, side="left"))
    if k0 < 1 or k0 >= len(idx):
        raise ValueError("start must leave at least one bar before it")
    if end is None:
        k1 = len(idx) - 1
    else:
        k1 = int(idx.searchsorted(pd.Timestamp(end) - BAR, side="right")) - 1
    if k1 < k0:
        raise ValueError("empty window")
    close = bars.close.to_numpy(dtype=np.float64)
    valid = bars.valid.to_numpy(dtype=np.bool_)
    if funding_matrix is not None:  # tests inject their own settlements
        fund = np.asarray(funding_matrix, dtype=np.float64)
    else:
        fund = funding_for(bars) if funding else np.zeros_like(close)
    force = np.zeros(len(idx), dtype=np.bool_)
    if rebalance is not None:
        step = pd.Timedelta(rebalance)
        closes = idx + BAR
        force = np.asarray((closes - pd.Timestamp("1970-01-01", tz="UTC")) % step == pd.Timedelta(0), dtype=np.bool_)
    out = _simulate(close, valid, np.ascontiguousarray(w.to_numpy()), fund, force, k0, k1,
                    float(capital), float(fee), float(max_gross))
    nav, pos, fpaid, gross, tk, tc, tdq, tpx, tfee, n_capped, n_prelist, n_deferred, blown = out
    win = idx[k0:k1 + 1]
    nav_index = pd.DatetimeIndex([idx[k0]]).append(win + BAR)
    coins = bars.coins
    fills = pd.DataFrame({
        "time": idx[tk] + BAR, "bar": tk, "coin": [coins[c] for c in tc], "dq": tdq, "price": tpx, "fee": tfee,
    })
    return Result(
        nav=pd.Series(nav, index=nav_index, name="nav"),
        positions=pd.DataFrame(pos, index=win, columns=coins),
        funding_paid=pd.DataFrame(fpaid, index=win, columns=coins),
        gross=pd.Series(gross, index=win, name="gross"),
        fills=fills,
        close=bars.close.iloc[k0:k1 + 1],
        open_px=bars.close.iloc[k0 - 1],
        fee_rate=float(fee),
        max_gross=float(max_gross),
        counters={"capped_closes": int(n_capped), "prelisting_weights": int(n_prelist),
                  "deferred_orders": int(n_deferred), "blown": bool(blown), "k0": k0, "k1": k1,
                  "g1_threshold": G1_DD},
    )
