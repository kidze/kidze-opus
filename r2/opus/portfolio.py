"""Organizer's portfolio: several entries run as SLEEVES of one fund.

Each sleeve is its own sub-account that starts with capital x alloc and trades its entry's weights x
(official scale x k). Sleeves are never rebalanced against each other (fixed budgets); the fund NAV is
the sum of the sleeve NAVs, marked on every 5-minute close. k is one constant for the whole fund,
chosen on dev so the fund's dev max drawdown is 20%, then frozen for the holdout.
"""
from __future__ import annotations

import pandas as pd

from .config import FEE_PER_SIDE, MAX_GROSS, START_CAPITAL, TARGET_DEV_DD
from .engine import backtest
from .metrics import nav_metrics


def sleeve_results(components, bars, k: float = 1.0, start=None, end=None, fee: float = FEE_PER_SIDE,
                   capital: float = START_CAPITAL) -> dict:
    out = {}
    for c in components:
        out[c["name"]] = backtest(c["weights"], bars, start=start, end=end, fee=fee, capital=capital * c["alloc"],
                                  scale=c["scale"] * k, rebalance=c.get("rebalance"))
    return out


def fund_nav(components, bars, k: float = 1.0, **kw) -> pd.Series:
    res = sleeve_results(components, bars, k=k, **kw)
    return pd.concat({n: r.nav for n, r in res.items()}, axis=1).sum(axis=1)


def k_max(components) -> float:
    return min(MAX_GROSS / (c["scale"] * float(c["weights"].abs().sum(axis=1).max()) or 1e-12) for c in components)


def scale_fund_for_dd(components, bars, target: float = TARGET_DEV_DD, tol: float = 2e-4, **kw) -> float:
    def dd(k):
        nav = fund_nav(components, bars, k=k, **kw)
        return float((nav / nav.cummax() - 1.0).min())

    hi = k_max(components)
    if dd(hi) > -target:
        return hi
    lo = 0.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        d = dd(mid)
        if abs(d + target) < tol:
            return mid
        lo, hi = (mid, hi) if d > -target else (lo, mid)
    return 0.5 * (lo + hi)


def fund_metrics(components, bars, k: float, **kw) -> tuple[dict, pd.Series]:
    res = sleeve_results(components, bars, k=k, **kw)
    nav = pd.concat({n: r.nav for n, r in res.items()}, axis=1).sum(axis=1)
    m = nav_metrics(nav)
    sm = {n: r.metrics() for n, r in res.items()}
    m["n_trades"] = int(sum(x["n_trades"] for x in sm.values()))
    m["trades_per_week"] = m["n_trades"] / (m["years"] * 365.25 / 7)
    m["fees_paid"] = float(sum(x["fees_paid"] for x in sm.values()))
    m["funding_paid"] = float(sum(x["funding_paid"] for x in sm.values()))
    m["sleeves"] = {n: {"cagr": x["cagr"], "max_dd": x["max_dd"], "calmar": x["calmar"]} for n, x in sm.items()}
    return m, nav
