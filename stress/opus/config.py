"""STRESS study constants (a copy of round 2's engine; round 1 and round 2 stay untouched).

Study 1 = three holdout windows (owner, 2026-12-17): every round-1 and round-2 entry, frozen, run on the
newest data and scored on the latest 6, 12 and 18 months, each at three sizes fixed on data before the window.
Dates are counted from T, the end of the newest data (owner's standing rule): T = 2026-12-17 16:10 UTC
(close of the last closed 5m bar at the 2026-12-17 23:12 local refresh). Window starts = T minus 6 / 12 / 18
calendar months, floored to the UTC day.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]          # C:\kidze-opus\r2
DATA_DIR = ROOT / "data"
DEV_DIR = DATA_DIR / "dev"      # bars with open time < H + outside data known before H (what contestants see)
FULL_DIR = DATA_DIR / "full"    # created only at the unseal, after r2/PICKS.md is frozen
SEALED_EXT = ROOT / "sealed" / "ext_raw"              # organizer only: full-history outside data
SOURCE_RAW = Path(r"C:\kidze-td\data\raw")           # read-only source; organizer scripts only

COINS = ("btc", "eth", "sol", "xrp", "ada", "doge")
BAR = pd.Timedelta("5min")

T_DATA = pd.Timestamp("2026-12-17 16:10", tz="UTC")     # end of the newest data (the full copy is cut here)
DEV_START = pd.Timestamp("2020-01-01 00:00", tz="UTC")  # dev scoring window opens (data before = warm-up)
H = pd.Timestamp("2025-12-17 00:00", tz="UTC")          # = the 12-month window start (engine default only)
WINDOWS = {"6m": pd.Timestamp("2026-06-17 00:00", tz="UTC"),    # latest 6 months
           "12m": pd.Timestamp("2025-12-17 00:00", tz="UTC"),   # latest 12 months
           "18m": pd.Timestamp("2025-06-17 00:00", tz="UTC")}   # latest 18 months
SIZES = (0.15, 0.20, 0.25)     # each entry sized to this max drawdown on 2020-01-01 -> window start
LATE_STARTS = tuple(pd.Timestamp(s, tz="UTC") for s in ("2022-01-01", "2023-01-01", "2024-01-01", "2025-01-01"))
RECENT_START = pd.Timestamp("2024-01-01 00:00", tz="UTC")  # "recent dev" = 2024-01-01 -> H
AI_CUTOFF = pd.Timestamp("2026-07-01 00:00", tz="UTC")     # after the contestant models' knowledge cutoff (report only)

START_CAPITAL = 100_000.0
FEE_PER_SIDE = 0.0010      # 10 bps of traded notional on every buy and every sell (fee + slippage)
FEE_STRESS = 0.0020        # stress test: double cost
MAX_GROSS = 5.0            # hard cap on sum(|weights|); larger targets are scaled down
TARGET_DEV_DD = 0.20       # official board: every entry scaled so its dev max drawdown = 20%
G1_DD = -0.35              # owner's gate: any peak-to-trough of -35% or worse fails
FUNDING_LAG = pd.Timedelta("1min")  # a settled funding rate becomes a usable signal 1 minute after settlement
