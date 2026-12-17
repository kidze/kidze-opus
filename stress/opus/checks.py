"""Look-ahead check and entry validation.

Look-ahead check (owner's standing order: before every backtest): the strategy is run on the full data,
then again, for each cut bar, on four altered copies: rows after the cut DELETED; REPLACED by a random
walk; multiplied by 3 (a rally); divided by 3 (a crash). In every copy each weight up to and including
the cut bar must equal the full run. Any difference means the strategy read the future (or is not
deterministic). The rally/crash copies catch the classic leak of reading an unfinished hour or day.
Round 2: every altered copy also alters the side inputs after the cut (funding_rate: random / x3 / sign
flipped; ext: redrawn from its own past / x3 / divided by 3), so a peek at future funding or outside
data fails the same way.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .config import DEV_START, FEE_PER_SIDE, FEE_STRESS, H, LATE_STARTS, MAX_GROSS, RECENT_START, TARGET_DEV_DD
from .data import Bars, load_dev
from .engine import align_weights, backtest
from .sizing import scale_for_dd


def _perturbed(bars: Bars, c: int, rng) -> Bars:
    """Rows after c replaced by a random walk (prices, wicks, volumes); listing dates kept."""
    n = len(bars)
    if c >= n - 1:
        return bars
    o, h, lo, cl, v = (getattr(bars, f).copy() for f in ("open", "high", "low", "close", "volume"))
    valid = bars.valid.copy()
    tail = n - c - 1
    for coin in bars.coins:
        orig = bars.close[coin].to_numpy()
        listed = ~np.isnan(orig)
        past = orig[max(0, c - 3000):c + 1]
        past = past[~np.isnan(past)]
        sig = float(np.nanstd(np.diff(np.log(past)))) if len(past) > 50 else 0.004
        sig = sig if np.isfinite(sig) and sig > 0 else 0.004
        start_px = orig[c] if listed[c] else (orig[listed][0] if listed.any() else np.nan)
        steps = rng.normal(0, sig, tail)
        path = start_px * np.exp(np.cumsum(steps))
        prev = np.concatenate(([start_px], path[:-1]))
        wick = np.abs(rng.normal(0, sig, tail))
        vol_src = bars.volume[coin].to_numpy()[: c + 1]
        vol_src = vol_src[~np.isnan(vol_src)]
        vols = rng.choice(vol_src, tail) * rng.uniform(0.2, 3.0, tail) if len(vol_src) else rng.uniform(0, 1, tail)
        fut_listed = listed[c + 1:]
        nan = np.full(tail, np.nan)
        o.iloc[c + 1:, o.columns.get_loc(coin)] = np.where(fut_listed, prev, nan)
        cl.iloc[c + 1:, cl.columns.get_loc(coin)] = np.where(fut_listed, path, nan)
        h.iloc[c + 1:, h.columns.get_loc(coin)] = np.where(fut_listed, np.maximum(prev, path) * (1 + wick), nan)
        lo.iloc[c + 1:, lo.columns.get_loc(coin)] = np.where(fut_listed, np.minimum(prev, path) * (1 - wick), nan)
        v.iloc[c + 1:, v.columns.get_loc(coin)] = np.where(fut_listed, vols, nan)
        valid.iloc[c + 1:, valid.columns.get_loc(coin)] = fut_listed
    fr, ext = _side_random(bars, c, rng)
    return Bars(o, h, lo, cl, v, valid, funding_rate=fr, ext=ext)


def _side_random(bars: Bars, c: int, rng):
    """Side inputs after c: funding = random rates 3x the past spread; ext = values redrawn from the
    column's own past (NaN pattern kept)."""
    fr, ext = bars.funding_rate.copy(), bars.ext.copy()
    tail = len(bars) - c - 1
    if tail <= 0:
        return fr, ext
    past = fr.iloc[max(0, c - 20000):c + 1].to_numpy(dtype=float)
    sd = float(np.nanstd(past)) if np.isfinite(np.nanstd(past)) and np.nanstd(past) > 0 else 1e-4
    after = fr.iloc[c + 1:].to_numpy(dtype=float)
    fr.iloc[c + 1:] = np.where(np.isnan(after), np.nan, rng.normal(0.0, 3 * sd, after.shape))
    for col in ext.columns:
        x = ext[col].to_numpy(dtype=float)
        src = x[: c + 1][~np.isnan(x[: c + 1])]
        draw = rng.choice(src, tail) if len(src) else rng.normal(0.0, 1.0, tail)
        ext.iloc[c + 1:, ext.columns.get_loc(col)] = np.where(np.isnan(x[c + 1:]), np.nan, draw)
    return fr, ext


def _shocked(bars: Bars, c: int, factor: float, vol_factor: float) -> Bars:
    """Rows after c: every price multiplied by `factor` (a jump right after the cut), volume by
    `vol_factor`. Any read of a bar after c - including the rest of an unfinished hour/day - flips."""
    if c >= len(bars) - 1:
        return bars
    out = []
    for f in ("open", "high", "low", "close", "volume"):
        x = getattr(bars, f).copy()
        x.iloc[c + 1:] = x.iloc[c + 1:] * (vol_factor if f == "volume" else factor)
        out.append(x)
    fr, ext = bars.funding_rate.copy(), bars.ext.copy()
    if factor > 1:   # rally: funding x3 and up; outside data x3
        fr.iloc[c + 1:] = fr.iloc[c + 1:] * 3.0 + 3e-4
    else:            # crash: funding flipped negative; outside data /3
        fr.iloc[c + 1:] = -fr.iloc[c + 1:] * 3.0 - 3e-4
    ext.iloc[c + 1:] = ext.iloc[c + 1:] * factor
    return Bars(*out, bars.valid.copy(), funding_rate=fr, ext=ext)


def _pick_cuts(bars: Bars, n_cuts: int, seed: int, full: pd.DataFrame | None = None) -> list[int]:
    """Cut bars: 2 special closes (end of a UTC day, mid-hour) + half of n_cuts at rows where the
    full-run weights CHANGE (a rare-event peek shows exactly there) + the rest at random rows."""
    idx = bars.index
    lo = int(idx.searchsorted(max(DEV_START, idx[0] + pd.Timedelta(days=60))))
    hi = len(idx) - 2
    rng = np.random.default_rng(seed)
    cuts = set()
    for s in (idx[(idx.hour == 23) & (idx.minute == 55)], idx[idx.minute == 25]):
        s = s[(s >= idx[lo]) & (s <= idx[hi])]
        if len(s):
            cuts.add(int(idx.get_loc(s[int(rng.integers(len(s)))])))
    n_change = (n_cuts + 1) // 2
    if full is not None and hi > lo:
        x = full.to_numpy()
        changed = np.flatnonzero(np.any(x[1:] != x[:-1], axis=1)) + 1
        changed = changed[(changed >= lo) & (changed <= hi)]
        if len(changed):
            for c in rng.choice(changed, size=min(n_change, len(changed)), replace=False):
                cuts.add(int(c))
    target = 2 + n_cuts
    tries = 0
    while len(cuts) < target and tries < 1000 and hi > lo:
        cuts.add(int(rng.integers(lo, hi)))
        tries += 1
    return sorted(cuts)


def _compare(a: pd.DataFrame, b: pd.DataFrame, upto: int, tol: float):
    x = a.iloc[: upto + 1].to_numpy()
    y = b.iloc[: upto + 1].to_numpy()
    bad = ~np.isclose(x, y, rtol=tol, atol=tol, equal_nan=True)
    if not bad.any():
        return None
    r, c = np.argwhere(bad)[0]
    return {"time": str(a.index[r]), "coin": a.columns[c], "full_run": float(x[r, c]), "cut_run": float(y[r, c])}


def lookahead_check(make_weights, bars: Bars, n_cuts: int = 6, seed: int = 0, tol: float = 1e-9,
                    full: pd.DataFrame | None = None, verbose: bool = True) -> dict:
    """Run make_weights on full data, on data cut at each cut bar, and on data randomized after it."""
    if full is None:
        full = align_weights(make_weights(bars), bars)
    rng = np.random.default_rng(seed + 1)
    cuts = _pick_cuts(bars, n_cuts, seed, full)
    fails = []
    for c in cuts:
        for mode in ("cut", "random-future", "rally-future", "crash-future"):
            if mode == "cut":
                b = bars.head_rows(c + 1)
            elif mode == "random-future":
                b = _perturbed(bars, c, rng)
            elif mode == "rally-future":
                b = _shocked(bars, c, 3.0, 20.0)
            else:
                b = _shocked(bars, c, 1.0 / 3.0, 0.05)
            w = align_weights(make_weights(b), b)
            diff = _compare(full, w, c, tol)
            tag = f"{mode} at {bars.index[c]}"
            if diff:
                fails.append({"check": tag, **diff})
            if verbose:
                print(f"  look-ahead {tag}: {'FAIL ' + json.dumps(diff) if diff else 'ok'}", flush=True)
    return {"pass": not fails, "cuts": [str(bars.index[c]) for c in cuts], "failures": fails}


def load_entry(path):
    path = Path(path).resolve()
    name = "entry_" + "_".join(path.with_suffix("").parts[-3:]).replace("-", "_").replace(".", "_")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.pop(0)
    for attr in ("make_weights", "NAME", "DESCRIPTION"):
        if not hasattr(mod, attr):
            raise AttributeError(f"{path.name} must define {attr}")
    return mod


def _short(m: dict) -> dict:
    keys = ("cagr", "max_dd", "calmar", "sharpe", "total_return", "n_trades", "trades_per_week", "win_rate",
            "profit_factor", "avg_hold_hours", "exposure", "avg_gross", "turnover_per_year", "fees_paid",
            "funding_paid", "worst_month", "pct_months_up", "longest_dd_days", "long_share", "g1_pass", "per_year")
    return {k: m[k] for k in keys}


def validate_entry(path, n_cuts: int = 6, write: bool = True) -> dict:
    """Everything the organizer will run on an entry, on DEV data only. Writes <entry>.scorecard.json."""
    path = Path(path)
    mod = load_entry(path)
    bars = load_dev()
    t = time.time()
    raw = mod.make_weights(bars)
    secs = time.time() - t
    w = align_weights(raw, bars)
    problems = []
    raw_cols = [raw.name] if isinstance(raw, pd.Series) else list(raw.columns)
    unknown = [c for c in raw_cols if c not in bars.coins]
    if unknown:
        problems.append(f"unknown weight columns {unknown} (must be among {bars.coins})")
    if not np.isfinite(w.to_numpy()).all():
        problems.append("weights contain inf")
    gross = w.abs().sum(axis=1)
    if (w.abs() > 0).where(~bars.listed, False).to_numpy().any():
        problems.append("non-zero weight on a coin before its listing")
    print(f"[{mod.NAME}] make_weights: {secs:.1f}s; max gross {gross.max():.2f}; in market {float((gross > 0).mean()):.1%}")
    again = align_weights(mod.make_weights(bars), bars)
    if not np.array_equal(again.to_numpy(), w.to_numpy()):
        problems.append("not deterministic: two runs on the same data differ")
    la = lookahead_check(mod.make_weights, bars, n_cuts=n_cuts, full=w)
    if not la["pass"]:
        problems.append("LOOK-AHEAD: weights change when future data changes")
    reb = getattr(mod, "REBALANCE", None)
    base = backtest(w, bars, fee=FEE_PER_SIDE, rebalance=reb).metrics()
    stress = backtest(w, bars, fee=FEE_STRESS, rebalance=reb).metrics()
    s = scale_for_dd(w, bars, target=TARGET_DEV_DD, rebalance=reb)
    sb = backtest(w, bars, fee=FEE_PER_SIDE, scale=s, rebalance=reb).metrics()
    ss = backtest(w, bars, fee=FEE_STRESS, scale=s, rebalance=reb).metrics()
    lag = backtest(w.shift(1).fillna(0.0), bars, fee=FEE_PER_SIDE, scale=s, rebalance=reb).metrics()
    late = {}
    for st in LATE_STARTS:  # owner: later starts / recent years count more
        m = backtest(w, bars, fee=FEE_PER_SIDE, scale=s, rebalance=reb, start=st).metrics()
        late[str(st.date())] = {k: m[k] for k in ("cagr", "max_dd", "calmar", "total_return", "trades_per_week")}
    card = {
        "name": mod.NAME, "file": str(path), "description": mod.DESCRIPTION, "seconds_per_run": round(secs, 1),
        "rebalance": reb,
        "pass": not problems, "problems": problems, "lookahead": la,
        "max_gross_target": float(gross.max()), "time_in_market": float((gross > 0).mean()),
        "dev_as_submitted": _short(base), "dev_as_submitted_2x_cost": _short(stress),
        "official_scale": s, "dev_official": _short(sb), "dev_official_2x_cost": _short(ss),
        "dev_official_filled_5min_late": _short(lag),
        "dev_official_late_starts": late,
        "dev_recent_calmar": late[str(RECENT_START.date())]["calmar"],
    }
    if write:
        out = path.with_suffix(".scorecard.json")
        out.write_text(json.dumps(card, indent=1, default=str))
    print_card(card)
    return card


def _fmt(m):
    return (f"CAGR {m['cagr']:+.1%}  maxDD {m['max_dd']:.1%}  Calmar {m['calmar']:.2f}  Sharpe {m['sharpe']:.2f}  "
            f"trades {m['n_trades']} ({m['trades_per_week']:.1f}/wk)  PF {m['profit_factor']:.2f}  "
            f"fees ${m['fees_paid']:,.0f}  funding ${m['funding_paid']:,.0f}")


def print_card(card):
    print(f"\n=== {card['name']} : {'PASS' if card['pass'] else 'FAIL ' + '; '.join(card['problems'])}")
    print(f"dev as submitted     : {_fmt(card['dev_as_submitted'])}")
    print(f"dev as submitted 2x  : {_fmt(card['dev_as_submitted_2x_cost'])}")
    print(f"official scale {card['official_scale']:.3f} (dev max drawdown {TARGET_DEV_DD:.0%})")
    print(f"dev official         : {_fmt(card['dev_official'])}")
    print(f"dev official 2x cost : {_fmt(card['dev_official_2x_cost'])}")
    print(f"dev official 5m late : {_fmt(card['dev_official_filled_5min_late'])}")
    print("per year (official)  : " + "  ".join(f"{y} {r:+.0%}" for y, r in card["dev_official"]["per_year"].items()))
    print("later starts -> H    : " + "  ".join(f"from {k}: CAGR {v['cagr']:+.0%} DD {v['max_dd']:.0%} Calmar {v['calmar']:.2f}"
                                               for k, v in card.get("dev_official_late_starts", {}).items()))
