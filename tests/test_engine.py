"""Proof of the money formula. Run: .venv/Scripts/python.exe tests/test_engine.py  (no pytest needed)

Part 1: hand-computed accounts (numbers worked out on paper in the comments).
Part 2: engine vs the independent broker-style reference on 300 random accounts.
Part 3: the wrapper (Bars + metrics): episode P&L sums to the NAV change, sparse weights, rebalance.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import opus  # noqa: F401,E402  (priority + threads)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from opus.data import Bars  # noqa: E402
from opus.engine import _simulate, backtest  # noqa: E402
from opus.reference import reference_nav  # noqa: E402

FEE = 0.001
FAILS = []


def check(name, got, want, tol=1e-6):
    got = np.asarray(got, dtype=float)
    want = np.asarray(want, dtype=float)
    ok = got.shape == want.shape and np.allclose(got, want, rtol=0, atol=tol)
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n   got  {got.tolist()}\n   want {want.tolist()}"))
    if not ok:
        FAILS.append(name)


def core(closes, weights, k0, k1, valid=None, fund=None, force=None, max_gross=5.0, fee=FEE):
    c = np.array(closes, dtype=float)
    if c.ndim == 1:
        c = c[:, None]
    w = np.array(weights, dtype=float)
    if w.ndim == 1:
        w = w[:, None]
    v = np.ones_like(c, dtype=bool) if valid is None else np.array(valid, dtype=bool).reshape(c.shape)
    f = np.zeros_like(c) if fund is None else np.array(fund, dtype=float).reshape(c.shape)
    fo = np.zeros(len(c), dtype=bool) if force is None else np.array(force, dtype=bool)
    return _simulate(c, v, w, f, fo, k0, k1, 100_000.0, fee, max_gross)


# ---------------------------------------------------------------- Part 1: by hand
# A long win: buy 1000 @100 (fee 100), mark 100/105/110, sell @110 (fee 110): 100000+10000-210
out = core([100, 100, 105, 110, 110], [1, 1, 1, 0, 0], 1, 4)
check("A long win", out[0], [100000, 99900, 104900, 109790, 109790])
# B short win: sell 1000 @100 (fee 100), buy back @90 (fee 90): 100000+10000-190
out = core([100, 100, 95, 90, 90], [-1, -1, -1, 0, 0], 1, 4)
check("B short win", out[0], [100000, 99900, 104900, 109810, 109810])
# C short loss: sell 1000 @100, buy back @120 (fee 120): 100000-20000-220
out = core([100, 100, 110, 120, 120], [-1, -1, -1, 0, 0], 1, 4)
check("C short loss", out[0], [100000, 99900, 89900, 79780, 79780])
# D funding: long 1000 @100 over a settlement of +0.01%: pays 1000*100*0.0001 = 10
out = core([100, 100, 100, 100], [1, 1, 1, 1], 1, 3, fund=[0, 0, 0.0001, 0])
check("D funding long pays", out[0], [100000, 99900, 99890, 99890])
check("D funding paid recorded", out[2][:, 0], [0, 10, 0])
out = core([100, 100, 100, 100], [-1, -1, -1, -1], 1, 3, fund=[0, 0, 0.0001, 0])
check("D funding short receives", out[0], [100000, 99900, 99910, 99910])
# E flip at 110: NAV 109900 -> target -1 -> -999.0909 contracts; traded 1999.0909*110 = 219900 -> fee 219.9
out = core([100, 100, 110, 110, 110], [1, 1, -1, -1, -1], 1, 4)
check("E flip", out[0], [100000, 99900, 109680.1, 109680.1, 109680.1])
# F still open at the end: marked, no exit fee
out = core([100, 100, 120], [1, 1, 1], 1, 2)
check("F open at end", out[0], [100000, 99900, 119900])
# G order on a missing bar waits: target set at invalid bar 2, filled at bar 3 @110: 909.0909 contracts, fee 100
out = core([100, 100, 100, 110, 110], [0, 0, 1, 1, 1], 1, 4, valid=[1, 1, 0, 1, 1])
check("G deferred fill", out[0], [100000, 100000, 100000, 99900, 99900])
check("G deferred count", [out[11]], [1])
# H weight before listing ignored and counted; first fill when listed @50: 2000 contracts, fee 100
c = [[100, np.nan], [100, np.nan], [100, 50], [100, 50]]
out = core(c, [[0, 1], [0, 1], [0, 1], [0, 1]], 1, 3, valid=[[1, 0], [1, 0], [1, 1], [1, 1]])
check("H pre-listing", out[0], [100000, 100000, 99900, 99900])
check("H pre-listing count", [out[10]], [2])
# I gross cap 5: targets 4+4 scaled to 2.5+2.5 -> 2500 contracts each, fees 2*250
out = core([[100, 100]] * 3, [[4, 4]] * 3, 1, 2)
check("I gross cap", out[0], [100000, 99500, 99500])
check("I capped count", [out[9]], [2])
# J dead account: 2x long, price 100 -> 40: NAV -20200 -> 0 for the rest
out = core([100, 100, 40, 40], [2, 2, 2, 2], 1, 3)
check("J blown", out[0], [100000, 99800, 0, 0])
check("J blown flag", [out[12]], [1])
# K forced re-size at bar 2 @200: NAV 199900 -> 999.5 contracts, sell 0.5 (fee 0.1)
out = core([100, 100, 200, 200], [1, 1, 1, 1], 1, 3, force=[0, 0, 1, 0])
check("K forced re-size", out[0], [100000, 99900, 199899.9, 199899.9])
# L two coins, sizing at one close uses the same pre-trade NAV for both
# buy A 0.5*100000/100=500, B -0.5*100000/50=-1000; fees 50+50; A->110, B->40: +5000 +10000
out = core([[100, 50], [100, 50], [110, 40]], [[0.5, -0.5]] * 3, 1, 2)
check("L two coins", out[0], [100000, 99900, 114900])
# M resize up then down inside one long (no change of direction)
# open 0.5 @100: 500 contracts fee 50; at 120 NAV 109950 -> target 1.0 = 916.25 contracts, buy 416.25 fee 49.95
out = core([100, 100, 120, 120], [0.5, 0.5, 1.0, 1.0], 1, 3)
check("M resize", out[0], [100000, 99950, 109900.05, 109900.05])

# ---------------------------------------------------------------- Part 2: random vs reference
rng = np.random.default_rng(7)
worst = 0.0
for case in range(300):
    n = int(rng.integers(50, 600))
    m = int(rng.integers(1, 5))
    px = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, (n, m)), axis=0))
    for c in range(m):  # some coins listed late
        if rng.random() < 0.3:
            px[: int(rng.integers(1, n // 2)), c] = np.nan
    valid = (rng.random((n, m)) > 0.05) & ~np.isnan(px)
    # weights that change at random times, with flats, flips and occasional large values
    w = np.zeros((n, m))
    for c in range(m):
        cur = 0.0
        for t in range(n):
            if rng.random() < 0.08:
                cur = float(rng.choice([0.0, rng.normal(0, 1.2), rng.normal(0, 3)]))
            w[t, c] = cur
    fund = np.where(rng.random((n, m)) < 0.04, rng.normal(0, 0.0005, (n, m)), 0.0)
    force = rng.random(n) < 0.01
    k0 = int(rng.integers(1, n // 3))
    k1 = int(rng.integers(k0, n))
    mg = float(rng.choice([2.0, 5.0]))
    eng = _simulate(px, valid, w, fund, force, k0, k1, 100_000.0, FEE, mg)[0]
    ref = reference_nav(px.tolist(), valid.tolist(), w.tolist(), fund.tolist(), force.tolist(), k0, k1, 100_000.0, FEE, mg)
    ref = np.array(ref)
    scale = np.maximum(np.abs(ref), 1.0)
    err = float(np.max(np.abs(eng - ref) / scale))
    worst = max(worst, err)
    if not (len(eng) == len(ref) and err < 1e-9):
        FAILS.append(f"random case {case}")
        print(f"FAIL random case {case}: max rel err {err}")
        break
print(f"{'PASS' if worst < 1e-9 else 'FAIL'} 300 random accounts vs reference (worst relative error {worst:.2e})")

# ---------------------------------------------------------------- Part 3: wrapper + metrics
n, m = 3000, 3
idx = pd.date_range("2021-01-01", periods=n, freq="5min", tz="UTC", name="open_time")
px = 100 * np.exp(np.cumsum(rng.normal(0, 0.004, (n, m)), axis=0))
px[:500, 2] = np.nan
cols = ["btc", "eth", "sol"]
close = pd.DataFrame(px, index=idx, columns=cols)
bars = Bars(close, close, close, close, close * 0 + 1, close.notna())
wt = pd.DataFrame(np.where(rng.random((n, m)) < 0.02, rng.normal(0, 1, (n, m)), np.nan), index=idx, columns=cols).ffill()
fm = np.where(rng.random((n, m)) < 0.01, rng.normal(0, 0.0005, (n, m)), 0.0)
res = backtest(wt, bars, start=idx[10], funding_matrix=fm)
met = res.metrics()
check("episodes P&L sum = NAV change", [met["reconcile_err"]], [0.0], tol=1e-6)
check("fills fees = metrics fees", [res.fills["fee"].sum()], [met["fees_paid"]], tol=1e-9)
# sparse hourly weights are held until the next row
sparse = wt.iloc[::12]
res2 = backtest(sparse, bars, start=idx[10], funding_matrix=fm)
res3 = backtest(sparse.reindex(idx).ffill(), bars, start=idx[10], funding_matrix=fm)
check("sparse weights = forward-filled weights", res2.nav.to_numpy(), res3.nav.to_numpy(), tol=1e-9)
# end: last bar closing on or before `end`
res4 = backtest(wt, bars, start=idx[10], end=idx[100], funding_matrix=fm)
check("end = close of the bar opening 5m before end", [res4.nav.index[-1] == idx[100]], [True])
check("first NAV stamped at start", [res4.nav.index[0] == idx[10]], [True])
# scale doubles the targets
r5 = backtest(wt, bars, start=idx[10], funding_matrix=fm, scale=2.0)
r6 = backtest(wt * 2.0, bars, start=idx[10], funding_matrix=fm)
check("scale=2 equals weights*2", r5.nav.to_numpy(), r6.nav.to_numpy(), tol=1e-9)

print("\nALL PASS" if not FAILS else f"\n{len(FAILS)} FAILED: {FAILS}")
sys.exit(1 if FAILS else 0)
