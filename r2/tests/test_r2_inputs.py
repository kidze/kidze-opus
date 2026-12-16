"""Round-2 side inputs: timing of funding_rate / ext, consistency across cut dates, and planted leaks.

Run: .venv/Scripts/python.exe r2/tests/test_r2_inputs.py
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import opus  # noqa: F401,E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from opus.checks import lookahead_check  # noqa: E402
from opus.config import BAR, COINS, DEV_DIR, SEALED_EXT  # noqa: E402
from opus.data import _frames_from_dir, load_dev, prepare  # noqa: E402

ok = True


def check(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg, flush=True)
    ok &= bool(cond)


bars = load_dev()
idx = bars.index

# ---- 1. funding signal: a settlement becomes visible at the first bar CLOSE >= settlement + 1 min
f = pd.read_parquet(DEV_DIR / "funding_btc.parquet")
s_all = pd.to_datetime(f["timestamp_ms"], unit="ms", utc=True).dt.round("1min")
t_set = s_all[(s_all > pd.Timestamp("2023-03-01", tz="UTC"))].iloc[0]          # some 8h settlement
rate = float(f.loc[s_all == t_set, "funding_rate"].iloc[-1])
prev_rate = float(f.loc[s_all < t_set, "funding_rate"].iloc[-1])
row_before = idx.get_loc(t_set - BAR)   # bar closing exactly at the settlement: rate not yet usable
row_after = idx.get_loc(t_set)          # bar closing 5 min after: usable
check(bars.funding_rate["btc"].iloc[row_before] == prev_rate and bars.funding_rate["btc"].iloc[row_after] == rate,
      f"funding settled {t_set} visible from the close {t_set + BAR}, not at {t_set}")

# ---- 2. ext: a value is visible at the first bar close >= available_at
e = pd.read_parquet(DEV_DIR / "ext_equity.parquet")
at = pd.to_datetime(e["available_at"], utc=True)
j = int(np.flatnonzero(at > pd.Timestamp("2023-06-01", tz="UTC"))[0])
a0, v0, v_prev = at.iloc[j], float(e["spx"].iloc[j]), float(e["spx"].iloc[j - 1])
r_on = idx.get_loc(a0 - BAR)            # bar whose close == available_at: visible
r_pre = idx.get_loc(a0 - 2 * BAR)
check(bars.ext["spx"].iloc[r_on] == v0 and bars.ext["spx"].iloc[r_pre] == v_prev,
      f"spx known at {a0} shows on the bar closing at {a0}, the previous value one bar earlier")
check(set(bars.ext.columns) >= {"spx", "ndx", "vix", "ust10y", "ust2y", "be10y", "usd_broad", "wti", "fng",
                                "stable_usd", "cb_btc", "cb_eth", "btc_mvrv", "eth_active"}, "all outside series present")
check(list(bars.funding_rate.columns) == list(COINS), "funding_rate has the six coins")

# ---- 3. HTF side inputs = value known at the HTF bar close
h = bars.resample("1D")
d0 = pd.Timestamp("2024-05-07", tz="UTC")
check(h.ext.loc[d0, "fng"] == bars.ext["fng"].loc[d0 + pd.Timedelta("1D") - BAR]
      and h.funding_rate.loc[d0, "eth"] == bars.funding_rate["eth"].loc[d0 + pd.Timedelta("1D") - BAR],
      "htf.ext / htf.funding_rate = value at the HTF bar's last 5m row")

# ---- 4. a different cut date leaves every earlier side value identical (the unseal's dev-consistency)
with tempfile.TemporaryDirectory() as tmp:
    cut2 = pd.Timestamp("2024-12-16", tz="UTC")
    prepare(Path(tmp), cut2)
    b2 = _frames_from_dir(Path(tmp))
    n = len(b2)
    same_fr = np.allclose(b2.funding_rate.to_numpy(), bars.funding_rate.iloc[:n].to_numpy(), equal_nan=True)
    same_ext = np.allclose(b2.ext.to_numpy(), bars.ext.iloc[:n][b2.ext.columns].to_numpy(), equal_nan=True)
    same_px = np.allclose(b2.close.to_numpy(), bars.close.iloc[:n].to_numpy(), equal_nan=True)
    check(b2.index[-1] == cut2 - BAR and same_fr and same_ext and same_px,
          f"data cut at {cut2.date()} reproduces every earlier bar, funding and ext value exactly")

# ---- 5. planted leaks must FAIL the look-ahead check, clean users of the inputs must PASS
small = bars.head_rows(idx.searchsorted(pd.Timestamp("2021-06-01", tz="UTC")))


def leak_ext(b):        # reads tomorrow's S&P value
    x = b.ext["spx"]
    s = np.sign(x.shift(-288) - x).fillna(0.0)
    return pd.DataFrame({"btc": s}, index=b.index)


def leak_funding(b):    # reads the NEXT settlement
    nxt = b.funding_rate["eth"].shift(-100)
    return pd.DataFrame({"eth": -np.sign(nxt).fillna(0.0)}, index=b.index)


def leak_daily_ext(b):  # daily fng aligned at the day's OPEN instead of its close
    hh = b.resample("1D")
    sig = np.sign(hh.ext["fng"] - 50).fillna(0.0)
    return pd.DataFrame({"sol": sig.reindex(b.index, method="ffill")}, index=b.index)


def clean(b):           # fng regime x funding carry, both read correctly
    hh = b.resample("1D")
    regime = hh.to_5m((hh.ext["fng"] < 40).astype(float))
    carry = -np.sign(b.funding_rate)
    return carry.mul(regime.fillna(0.0), axis=0) * 0.2


for name, fn, want in (("ext peek", leak_ext, False), ("funding peek", leak_funding, False),
                       ("daily ext at the day's open", leak_daily_ext, False), ("clean fng x carry", clean, True)):
    res = lookahead_check(fn, small, n_cuts=6, seed=3, verbose=False)
    check(res["pass"] == want, f"planted {name}: look-ahead {'PASS' if res['pass'] else 'FAIL'} (expected {'PASS' if want else 'FAIL'})")

print("\nALL PASS" if ok else "\nSOME FAILED")
sys.exit(0 if ok else 1)
