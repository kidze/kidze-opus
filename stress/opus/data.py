"""Market data: 5-minute Binance USDT-M perpetual candles for six coins.

Conventions (read these once, they decide every timing question):
- Every frame is indexed by the bar OPEN time (UTC). The bar at index t covers [t, t+5m) and
  CLOSES at t+5m.
- A strategy's weight at index t is decided at that bar's close (t+5m), using bars <= t only.
- Missing bars are forward-filled flat (open=high=low=close=previous close, volume 0) and
  flagged valid=False. Before a coin is listed its prices are NaN and valid=False.
- Higher timeframes: `bars.resample("1h")` builds complete candles; `htf.to_5m(x)` puts a value
  of a higher-timeframe bar on the 5m grid from the moment that bar has CLOSED, never earlier.
- ROUND 2 side inputs, already on the 5m grid and already point-in-time (value at row t = what was
  known at the close of bar t):
  * `bars.funding_rate` (rows x coins): the last SETTLED Binance funding rate, usable from 1 minute
    after its settlement (00:00 / 08:00 / 16:00 UTC; some coins settle more often at times).
  * `bars.ext` (rows x series): the free outside-data pack (see r2/CONTESTANT_GUIDE.md), each value
    from its conservative "available at" time onward; NaN before a series starts.
  * `htf.funding_rate` / `htf.ext`: the value known at the close of each higher-timeframe bar
    (bring results back with `htf.to_5m`).
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd

from .config import BAR, COINS, DEV_DIR, FULL_DIR, FUNDING_LAG, H, SEALED_EXT, SOURCE_RAW

FIELDS = ("open", "high", "low", "close", "volume")


class Bars:
    """Panel of 5m candles on one common UTC grid. Attributes open/high/low/close/volume/valid are
    DataFrames (rows = bar open times, columns = coins)."""

    def __init__(self, open, high, low, close, volume, valid, funding_rate=None, ext=None):
        self.open, self.high, self.low, self.close, self.volume = open, high, low, close, volume
        self.valid = valid
        self.funding_rate = funding_rate if funding_rate is not None else pd.DataFrame(index=close.index, columns=close.columns, dtype="float64")
        self.ext = ext if ext is not None else pd.DataFrame(index=close.index)

    # ---- shape -------------------------------------------------------------------------
    @property
    def index(self) -> pd.DatetimeIndex:
        return self.close.index

    @property
    def coins(self) -> list[str]:
        return list(self.close.columns)

    def __len__(self) -> int:
        return len(self.close)

    @property
    def listed(self) -> pd.DataFrame:
        """True from a coin's first real bar onward."""
        return self.close.notna()

    def coin(self, c: str) -> pd.DataFrame:
        """One coin as a DataFrame with open/high/low/close/volume/valid (NaN before listing)."""
        return pd.DataFrame({f: getattr(self, f)[c] for f in FIELDS + ("valid",)})

    # ---- slicing (used by the look-ahead checks) ---------------------------------------
    def head_rows(self, n: int) -> "Bars":
        """First n rows (a copy)."""
        return Bars(*(getattr(self, f).iloc[:n].copy() for f in FIELDS + ("valid",)),
                    funding_rate=self.funding_rate.iloc[:n].copy(), ext=self.ext.iloc[:n].copy())

    def subset(self, coins) -> "Bars":
        coins = list(coins)
        return Bars(*(getattr(self, f)[coins].copy() for f in FIELDS + ("valid",)),
                    funding_rate=self.funding_rate[coins].copy(), ext=self.ext.copy())

    # ---- higher timeframes -------------------------------------------------------------
    def resample(self, rule: str, origin="epoch") -> "HTF":
        """Complete higher-timeframe candles. rule: a pandas Timedelta string ('15min', '1h',
        '4h', '1D', '168h' ...). origin: 'epoch' (days start 00:00 UTC) or a Timestamp (weekly bars
        starting Monday 00:00: origin=pd.Timestamp('2019-09-02', tz='UTC'), rule='168h')."""
        return HTF(self, rule, origin)


class HTF:
    """Higher-timeframe candles built from a Bars panel. Index = HTF bar open time.

    Use `to_5m(x)` to bring any Series/DataFrame on this index back to the 5m grid; a value of the
    HTF bar opening at o is visible from the 5m row o + len - 5m (the row whose close is o + len)."""

    def __init__(self, bars: Bars, rule: str, origin="epoch"):
        self.bar_len = pd.Timedelta(rule)
        if self.bar_len % BAR != pd.Timedelta(0) or self.bar_len < BAR:
            raise ValueError("rule must be a positive multiple of 5 minutes")
        self.base_index = bars.index
        kw = dict(rule=self.bar_len, origin=origin, label="left", closed="left")
        # Price fields on the panel contain flat-filled gaps (valid=False); OHLC of an HTF bar is
        # computed from the 5m values as they are (a gap contributes a flat price).
        self.open = bars.open.resample(**kw).first()
        self.high = bars.high.resample(**kw).max()
        self.low = bars.low.resample(**kw).min()
        self.close = bars.close.resample(**kw).last()
        self.volume = bars.volume.resample(**kw).sum(min_count=1)
        self.nvalid = bars.valid.astype("int64").resample(**kw).sum()
        # The last HTF bar can be incomplete; to_5m never shows it (its close lies beyond the data).
        self._bars, self._kw, self._fr, self._ext = bars, kw, None, None

    @property
    def funding_rate(self) -> pd.DataFrame:
        """Last settled funding rate known at each HTF bar's close."""
        if self._fr is None:
            self._fr = self._bars.funding_rate.resample(**self._kw).last()
        return self._fr

    @property
    def ext(self) -> pd.DataFrame:
        """Outside-data values known at each HTF bar's close."""
        if self._ext is None:
            self._ext = self._bars.ext.resample(**self._kw).last()
        return self._ext

    @property
    def index(self) -> pd.DatetimeIndex:
        return self.close.index

    def to_5m(self, obj):
        """Map values indexed by HTF open time onto the 5m grid, visible only after the HTF bar closed."""
        shifted = obj.copy()
        shifted.index = obj.index + self.bar_len - BAR
        return shifted.reindex(self.base_index, method="ffill")


# ======================================================================================
# Loading
# ======================================================================================

def _frames_from_dir(d) -> Bars:
    per = {}
    for c in COINS:
        df = pd.read_parquet(d / f"{c}.parquet")
        df.index = pd.to_datetime(df.pop("timestamp"), unit="ms", utc=True)
        per[c] = df
    start = min(df.index[0] for df in per.values())
    end = min(df.index[-1] for df in per.values())  # common last bar: every coin has data up to it
    grid = pd.date_range(start, end, freq=BAR, tz="UTC", name="open_time")
    out = {f: {} for f in FIELDS}
    valid = {}
    for c, df in per.items():
        df = df.loc[:end]
        r = df.reindex(grid)
        present = r["close"].notna()
        listed = grid >= df.index[0]
        close = r["close"].ffill().where(listed)
        for f in ("open", "high", "low"):
            out[f][c] = r[f].where(present, close)  # gaps: flat at the last close
        out["close"][c] = close
        out["volume"][c] = r["volume"].where(present, 0.0).where(listed)
        valid[c] = pd.Series(present.values & listed, index=grid)
    frames = [pd.DataFrame(out[f], index=grid)[list(COINS)] for f in FIELDS]
    v = pd.DataFrame(valid, index=grid)[list(COINS)]
    return Bars(*frames, v, funding_rate=_funding_signal(d, grid), ext=_ext_frame(d, grid))


def _asof(values: pd.Series, known_at, grid: pd.DatetimeIndex) -> pd.Series:
    """Value at row t = the last observation with known_at <= close of bar t (= t + 5m)."""
    s = pd.Series(np.asarray(values, dtype="float64"), index=pd.DatetimeIndex(known_at)).dropna().sort_index()
    s = s[~s.index.duplicated(keep="last")]
    if s.empty:
        return pd.Series(np.nan, index=grid)
    pos = s.index.searchsorted(grid + BAR, side="right") - 1
    vals = s.to_numpy()
    return pd.Series(np.where(pos >= 0, vals[np.maximum(pos, 0)], np.nan), index=grid)


def _funding_signal(d, grid: pd.DatetimeIndex) -> pd.DataFrame:
    """Settled funding rates as a SIGNAL: known from settlement (rounded to the minute) + FUNDING_LAG."""
    out = {}
    for c in COINS:
        f = pd.read_parquet(d / f"funding_{c}.parquet")
        known = pd.to_datetime(f["timestamp_ms"], unit="ms", utc=True).dt.round("1min") + FUNDING_LAG
        out[c] = _asof(f["funding_rate"].to_numpy(), known, grid)
    return pd.DataFrame(out, index=grid)[list(COINS)]


def _ext_frame(d, grid: pd.DatetimeIndex) -> pd.DataFrame:
    """Every ext_*.parquet in the data dir, each column aligned as-of its `available_at`."""
    cols = {}
    for p in sorted(d.glob("ext_*.parquet")):
        df = pd.read_parquet(p)
        known = pd.to_datetime(df.pop("available_at"), utc=True)
        for col in df.columns:
            cols[col] = _asof(df[col].to_numpy(), known, grid)
    return pd.DataFrame(cols, index=grid)


def load_dev() -> Bars:
    """Development data: every bar that OPENS before H (2025-12-16 00:00 UTC) and every side input known
    by then. This is all contestants get."""
    b = _frames_from_dir(DEV_DIR)
    assert b.index[-1] < H, "dev data must end before H"
    return b


def load_full() -> Bars:
    """Full data including the holdout. Exists only after the unseal (organizer)."""
    if not (FULL_DIR / "MANIFEST.json").exists():
        raise PermissionError("holdout data is sealed until PICKS.md is frozen")
    return _frames_from_dir(FULL_DIR)


def _funding_matrix(bars: Bars, which: str) -> np.ndarray:
    """Engine-internal (NOT a signal). rate[k, c] = sum of Binance funding rates whose settlement
    falls on the close of bar k or strictly inside bar k (charged on the position held over bar k)."""
    d = DEV_DIR if which == "dev" else FULL_DIR
    m = np.zeros((len(bars), len(bars.coins)))
    for j, c in enumerate(bars.coins):
        f = pd.read_parquet(d / f"funding_{c}.parquet")
        s = pd.to_datetime(f["timestamp_ms"], unit="ms", utc=True).dt.round("1min")
        charge_open = s.dt.ceil("5min") - BAR
        pos = bars.index.get_indexer(pd.DatetimeIndex(charge_open))
        ok = pos >= 0
        np.add.at(m[:, j], pos[ok], f["funding_rate"].to_numpy()[ok])
    return m


# ======================================================================================
# Preparation (organizer only): copy from the kidze-td raw store, cut, hash
# ======================================================================================

def _sha(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def prepare(dest, cut: pd.Timestamp | None):
    """Copy bars + funding for COINS from SOURCE_RAW into dest. cut=H keeps bars opening before H and
    funding settlements at or before H (dev); cut=None keeps everything (full, at the unseal)."""
    dest.mkdir(parents=True, exist_ok=True)
    man = {"source": str(SOURCE_RAW), "cut": None if cut is None else str(cut), "coins": {}}
    for c in COINS:
        b = pd.read_parquet(SOURCE_RAW / f"{c}_5m_binance_perp.parquet")[["timestamp", *FIELDS]]
        f = pd.read_parquet(SOURCE_RAW / f"funding_binance_{c}usdt.parquet")[["timestamp_ms", "funding_rate"]]
        b = b.sort_values("timestamp").drop_duplicates("timestamp", keep="last").reset_index(drop=True)
        f = f.sort_values("timestamp_ms").drop_duplicates("timestamp_ms", keep="last").reset_index(drop=True)
        if cut is not None:
            cut_ms = int(cut.value // 1_000_000)
            b = b[b["timestamp"] < cut_ms]
            f = f[f["timestamp_ms"] <= cut_ms + 60_000]  # settlement stamps carry a few ms of jitter
            # (the settlement AT H is charged on the last dev bar; as a signal it is known only after H)
        b.to_parquet(dest / f"{c}.parquet", index=False)
        f.to_parquet(dest / f"funding_{c}.parquet", index=False)
        man["coins"][c] = {
            "bars": len(b),
            "first": str(pd.to_datetime(b["timestamp"].iloc[0], unit="ms", utc=True)),
            "last": str(pd.to_datetime(b["timestamp"].iloc[-1], unit="ms", utc=True)),
            "funding_rows": len(f),
            "sha_bars": _sha(dest / f"{c}.parquet"),
            "sha_funding": _sha(dest / f"funding_{c}.parquet"),
        }
    man["ext"] = {}
    for p in sorted(SEALED_EXT.glob("ext_*.parquet")):
        df = pd.read_parquet(p)
        if cut is not None:
            df = df[pd.to_datetime(df["available_at"], utc=True) <= cut]  # known by the close of the last dev bar
        df.to_parquet(dest / p.name, index=False)
        man["ext"][p.stem] = {"rows": len(df), "columns": [c for c in df.columns if c != "available_at"],
                              "last_available_at": str(pd.to_datetime(df["available_at"], utc=True).max()),
                              "sha": _sha(dest / p.name)}
    (dest / "MANIFEST.json").write_text(json.dumps(man, indent=1))
    return man
