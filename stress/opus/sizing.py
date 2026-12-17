"""Official sizing (as in the video): each entry is multiplied by one constant so its DEV max drawdown is
20%. The constant is fixed on dev and reused unchanged on the holdout."""
from __future__ import annotations

from .config import FEE_PER_SIDE, MAX_GROSS, TARGET_DEV_DD
from .engine import align_weights, backtest


def scale_for_dd(weights, bars, target: float = TARGET_DEV_DD, fee: float = FEE_PER_SIDE,
                 max_gross: float = MAX_GROSS, start=None, end=None, tol: float = 2e-4,
                 rebalance: str | None = None) -> float:
    w = align_weights(weights, bars)
    g = float(w.abs().sum(axis=1).max())
    if g <= 0:
        return 1.0
    hi = max_gross / g  # beyond this the gross cap binds and scaling changes nothing

    def dd(s):
        nav = backtest(w, bars, start=start, end=end, fee=fee, max_gross=max_gross, scale=s, rebalance=rebalance).nav
        return float((nav / nav.cummax() - 1.0).min())

    if dd(hi) > -target:
        return hi
    lo = 0.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        d = dd(mid)
        if abs(d + target) < tol:
            return mid
        if d > -target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
