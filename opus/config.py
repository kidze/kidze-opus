"""Fixed constants of the tournament. Changing any value here after the freeze voids the holdout."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DEV_DIR = DATA_DIR / "dev"      # bars with open time < H (what contestants see)
FULL_DIR = DATA_DIR / "full"    # created only at the unseal, after PICKS.md is frozen
SOURCE_RAW = Path(r"C:\kidze-td\data\raw")  # read-only source; organizer scripts only

COINS = ("btc", "eth", "sol", "xrp", "ada", "doge")
BAR = pd.Timedelta("5min")

DEV_START = pd.Timestamp("2020-01-01 00:00", tz="UTC")  # dev scoring window opens (data before = warm-up)
H = pd.Timestamp("2024-01-01 00:00", tz="UTC")          # holdout starts; dev data = bars opening before H

START_CAPITAL = 100_000.0
FEE_PER_SIDE = 0.0010      # 10 bps of traded notional on every buy and every sell (fee + slippage)
FEE_STRESS = 0.0020        # stress test: double cost
MAX_GROSS = 5.0            # hard cap on sum(|weights|); larger targets are scaled down
TARGET_DEV_DD = 0.20       # official board: every entry scaled so its dev max drawdown = 20%
G1_DD = -0.35              # owner's gate: any peak-to-trough of -35% or worse fails
