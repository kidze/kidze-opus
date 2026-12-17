"""Organizer only: download the free outside-data pack (full history, no API keys) into stress/sealed/ext_raw/.

Every file = one parquet with an `available_at` column (UTC: the first moment a trader could know the
value, chosen conservatively) and one or more value columns. prepare_data.py cuts it at H for the
contestants and aligns it as-of onto the 5m grid. Contestants never read this folder.

Sources and timing rules:
  FRED (fredgraph.csv, no key)
    spx (SP500), ndx (NASDAQCOM), vix (VIXCLS)  close of day D   -> available D+1 00:00 UTC (after the US close)
    ust10y (DGS10), ust2y (DGS2), be10y (T10YIE) yield of day D -> available D+1 12:00 UTC
    usd_broad (DTWEXBGS), wti (DCOILWTICO)      weekly releases  -> available D+8 00:00 UTC
  alternative.me Crypto Fear & Greed  value of day D (published at its start) -> available D 02:00 UTC
  DefiLlama total stablecoin supply   snapshot of day D                      -> available D+1 00:00 UTC
  Coinbase Exchange BTC-USD / ETH-USD hourly candles, close of hour h        -> available h+1h
  Coin Metrics community (btc, eth) daily on-chain metrics of day D          -> available D+2 00:00 UTC
"""
import sys
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

OUT = Path(__file__).resolve().parent / "ext_raw"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-client/1.0"}
START = pd.Timestamp("2019-06-01", tz="UTC")


def get(url, **kw):
    for i in range(5):
        try:
            r = requests.get(url, headers=UA, timeout=60, **kw)
            if r.status_code == 429:
                time.sleep(5 * (i + 1))
                continue
            r.raise_for_status()
            return r
        except requests.RequestException:
            if i == 4:
                raise
            time.sleep(3 * (i + 1))


def save(name, df):
    df = df.sort_values("available_at").reset_index(drop=True)
    df.to_parquet(OUT / f"{name}.parquet", index=False)
    cols = [c for c in df.columns if c != "available_at"]
    print(f"{name:10s} {len(df):7,d} rows  {df.available_at.iloc[0]} -> {df.available_at.iloc[-1]}  cols {cols}", flush=True)


def fred(series: dict, lag: pd.Timedelta, name: str):
    parts = []
    for col, sid in series.items():
        r = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}")
        d = pd.read_csv(StringIO(r.text))
        d.columns = ["date", col]
        d[col] = pd.to_numeric(d[col], errors="coerce")
        d = d.dropna()
        d["date"] = pd.to_datetime(d["date"]).dt.tz_localize("UTC")
        parts.append(d.set_index("date"))
    df = pd.concat(parts, axis=1).sort_index()
    df = df[df.index >= START - pd.Timedelta(days=400)]
    df["available_at"] = df.index + lag
    save(name, df.reset_index(drop=True))


def fng():
    r = get("https://api.alternative.me/fng/?limit=0&format=json").json()["data"]
    df = pd.DataFrame({"fng": [float(x["value"]) for x in r],
                       "date": pd.to_datetime([int(x["timestamp"]) for x in r], unit="s", utc=True)})
    df["available_at"] = df["date"] + pd.Timedelta(hours=2)
    save("ext_fng", df[["available_at", "fng"]])


def stable():
    r = get("https://stablecoins.llama.fi/stablecoincharts/all").json()
    df = pd.DataFrame({"date": pd.to_datetime([int(x["date"]) for x in r], unit="s", utc=True),
                       "stable_usd": [float(x.get("totalCirculatingUSD", {}).get("peggedUSD", float("nan"))) for x in r]})
    df = df.dropna()
    df["available_at"] = df["date"] + pd.Timedelta(days=1)
    save("ext_stable", df[["available_at", "stable_usd"]])


def coinbase():
    cols = {}
    end_all = pd.Timestamp.now(tz="UTC").floor("h")
    for prod, col in (("BTC-USD", "cb_btc"), ("ETH-USD", "cb_eth")):
        rows = []
        t = START
        while t < end_all:
            e = min(t + pd.Timedelta(hours=300), end_all)
            r = get(f"https://api.exchange.coinbase.com/products/{prod}/candles",
                    params={"granularity": 3600, "start": t.isoformat(), "end": e.isoformat()}).json()
            rows.extend(r)
            t = e
            time.sleep(0.15)
        d = pd.DataFrame(rows, columns=["time", "low", "high", "open", "close", "volume"]).drop_duplicates("time")
        d["start"] = pd.to_datetime(d["time"], unit="s", utc=True)
        d = d[d["start"] + pd.Timedelta(hours=1) <= pd.Timestamp.now(tz="UTC")]  # closed hours only
        cols[col] = d.set_index("start")["close"].astype(float).sort_index()
    df = pd.DataFrame(cols)
    df["available_at"] = df.index + pd.Timedelta(hours=1)
    save("ext_coinbase", df.reset_index(drop=True))


def onchain():
    metrics = "AdrActCnt,TxCnt,CapMVRVCur,HashRate"
    rows = []
    url = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
           f"?assets=btc,eth&metrics={metrics}&frequency=1d&page_size=10000&start_time={START:%Y-%m-%d}")
    while url:
        j = get(url).json()
        rows.extend(j.get("data", []))
        url = j.get("next_page_url")
    d = pd.DataFrame(rows)
    d["time"] = pd.to_datetime(d["time"], utc=True)
    ren = {"AdrActCnt": "active", "TxCnt": "tx", "CapMVRVCur": "mvrv", "HashRate": "hash"}
    wide = {}
    for a in ("btc", "eth"):
        x = d[d.asset == a].set_index("time")
        for m, short in ren.items():
            if m in x and x[m].notna().any():
                wide[f"{a}_{short}"] = pd.to_numeric(x[m], errors="coerce")
    df = pd.DataFrame(wide).sort_index()
    df["available_at"] = df.index + pd.Timedelta(days=2)
    save("ext_onchain", df.reset_index(drop=True))


if __name__ == "__main__":
    jobs = {
        "fred_eq": lambda: fred({"spx": "SP500", "ndx": "NASDAQCOM", "vix": "VIXCLS"}, pd.Timedelta(days=1), "ext_equity"),
        "fred_rates": lambda: fred({"ust10y": "DGS10", "ust2y": "DGS2", "be10y": "T10YIE"}, pd.Timedelta(hours=36), "ext_rates"),
        "fred_weekly": lambda: fred({"usd_broad": "DTWEXBGS", "wti": "DCOILWTICO"}, pd.Timedelta(days=8), "ext_macro_weekly"),
        "fng": fng, "stable": stable, "onchain": onchain, "coinbase": coinbase,
    }
    only = sys.argv[1:] or list(jobs)
    for k in only:
        try:
            jobs[k]()
        except Exception as e:  # one source failing must not stop the others
            print(f"{k}: FAILED {type(e).__name__}: {e}", flush=True)
