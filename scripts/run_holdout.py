"""Organizer: the ONE read of the holdout (2024-01-01 -> T).

Refuses unless PICKS.md and picks.json are committed and every entry folder still hashes as frozen.
Then copies the full data in, runs every frozen entry on it in its own process (with the
dev-consistency proof), and scores: official size, 2x cost, 5-minute-late fills, as submitted,
plus the continuous 2020 -> T view, the benchmarks and the organizer's fund.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import opus  # noqa: F401,E402

import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from opus.benchmarks import btc_buy_hold, equal_weight  # noqa: E402
from opus.config import DEV_START, FEE_PER_SIDE, FEE_STRESS, FULL_DIR, H  # noqa: E402
from opus.data import load_full  # noqa: E402
from opus.engine import backtest  # noqa: E402
from opus.portfolio import fund_metrics  # noqa: E402
from opus.risk import intrabar_worst  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from build_picks import run_parallel  # noqa: E402

PY = sys.executable
WDIR = ROOT / "results" / "weights"
OUT = ROOT / "results"


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def daily(nav):
    return nav.resample("1D", closed="right", label="right").last()


def main():
    global OUT, WDIR
    dry = "--dry-dev" in sys.argv  # code-path test on DEV data only: 'holdout' = 2023, nothing sealed is read
    if dry:
        OUT = Path(sys.argv[sys.argv.index("--dry-dev") + 1])
        WDIR = OUT / "results" / "weights"
        picks = json.loads((OUT / "picks.json").read_text())
        return evaluate(picks, dry=True)
    if git("status", "--porcelain", "PICKS.md", "picks.json") or not git("log", "-1", "--format=%H", "--", "PICKS.md"):
        sys.exit("refusing: PICKS.md / picks.json must be committed first")
    picks = json.loads((ROOT / "picks.json").read_text())
    for e in picks["entries"]:
        folder = (ROOT / e["file"]).parent
        now = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.glob("*.py"))}
        if any(now.get(k) != v for k, v in e["hashes"].items()):
            sys.exit(f"refusing: files changed since the freeze in {folder}")
    if not (FULL_DIR / "MANIFEST.json").exists():
        subprocess.run([PY, ROOT / "scripts" / "prepare_data.py", "full"], check=True, capture_output=True)
    run_parallel([[PY, ROOT / "scripts" / "entry_worker.py", ROOT / e["file"], "full", WDIR] for e in picks["entries"]])
    evaluate(picks, dry=False)


def evaluate(picks, dry):
    global H
    if dry:
        from opus.data import load_dev
        bars = load_dev()
        H = pd.Timestamp("2023-01-01", tz="UTC")
        mode = "dev"
    else:
        bars = load_full()
        mode = "full"
    T = bars.index[-1] + pd.Timedelta("5min")
    res = {"T": str(T), "H": str(H), "entries": [], "benchmarks": {}, "fund": {}}
    nav_h, nav_c = {}, {}
    comps = {}
    for e in picks["entries"]:
        tag = e["tag"]
        w = pd.read_parquet(WDIR / f"{tag}.{mode}.weights.parquet")
        info = json.loads((WDIR / f"{tag}.{mode}.json").read_text())
        s, reb = e["official_scale"], e["rebalance"]
        r_off = backtest(w, bars, start=H, scale=s, rebalance=reb)
        m = r_off.metrics()
        m["intrabar"] = intrabar_worst(r_off, bars)
        m2 = backtest(w, bars, start=H, scale=s, rebalance=reb, fee=FEE_STRESS).metrics()
        ml = backtest(w.shift(1).fillna(0.0), bars, start=H, scale=s, rebalance=reb).metrics()
        ms = backtest(w, bars, start=H, scale=1.0, rebalance=reb).metrics()
        r_c = backtest(w, bars, start=DEV_START, scale=s, rebalance=reb)
        mc = r_c.metrics()
        nav_h[tag], nav_c[tag] = daily(r_off.nav), daily(r_c.nav)
        comps[tag] = {"name": tag, "weights": w, "scale": s, "rebalance": reb}
        res["entries"].append({"tag": tag, "name": e["name"], "contestant": e["contestant"], "entry": e["entry"],
                               "valid_dev": e["checks"]["valid"], "dev_consistency_pass": info.get("dev_consistency_pass"),
                               "dev_consistency_first_diff": info.get("dev_consistency_first_diff"),
                               "official_scale": s, "dev": e["dev"], "holdout": m, "holdout_2x": m2,
                               "holdout_late": ml, "holdout_as_submitted": ms, "continuous": mc})
    for name, wf, reb in (("BTC buy & hold", btc_buy_hold(bars), "168h"), ("Equal-weight basket", equal_weight(bars), "168h")):
        r = backtest(wf, bars, start=H, rebalance=reb)
        rc = backtest(wf, bars, start=DEV_START, rebalance=reb)
        res["benchmarks"][name] = {"holdout": r.metrics(), "continuous": rc.metrics()}
        nav_h[name], nav_c[name] = daily(r.nav), daily(rc.nav)
    f = picks["fund"]
    members = [dict(comps[t], alloc=f["alloc"]) for t in f["members"]]
    fm, fnav = fund_metrics(members, bars, f["k"], start=H)
    fm2, _ = fund_metrics(members, bars, f["k"], start=H, fee=FEE_STRESS)
    fmc, fnavc = fund_metrics(members, bars, f["k"], start=DEV_START)
    res["fund"] = {"members": f["members"], "k": f["k"], "dev": f["dev"], "holdout": fm, "holdout_2x": fm2, "continuous": fmc}
    nav_h["FUND"], nav_c["FUND"] = daily(fnav), daily(fnavc)
    OUT.mkdir(exist_ok=True)
    (OUT / "holdout.json").write_text(json.dumps(res, indent=1, default=str))
    pd.DataFrame(nav_h).to_csv(OUT / "nav_holdout_daily.csv")
    pd.DataFrame(nav_c).to_csv(OUT / "nav_continuous_daily.csv")
    write_board(res)


def pct(x):
    return f"{x:+.1%}" if isinstance(x, (int, float)) and np.isfinite(x) else "n/a"


def write_board(res):
    rows = []
    for e in res["entries"]:
        h = e["holdout"]
        ok = e["valid_dev"] and e["dev_consistency_pass"]
        rows.append((h["calmar"] if ok else -99, f"| {e['tag']} | {pct(h['cagr'])} | {h['max_dd']:.1%} | **{h['calmar']:.2f}** | "
                     f"{'yes' if h['g1_pass'] else 'NO'} | {h['trades_per_week']:.1f} | {e['dev']['calmar']:.2f} | "
                     f"{e['holdout_2x']['calmar']:.2f} | {e['holdout_late']['calmar']:.2f} | "
                     f"{'ok' if ok else 'DISQUALIFIED'} | " + " ".join(f"{y}:{pct(v)}" for y, v in h["per_year"].items()) + " |"))
    for name, b in res["benchmarks"].items():
        h = b["holdout"]
        rows.append((h["calmar"], f"| {name} (benchmark, 1x) | {pct(h['cagr'])} | {h['max_dd']:.1%} | {h['calmar']:.2f} | "
                     f"{'yes' if h['g1_pass'] else 'NO'} | - | - | - | - | - | " + " ".join(f"{y}:{pct(v)}" for y, v in h["per_year"].items()) + " |"))
    f = res["fund"]
    h = f["holdout"]
    rows.append((h["calmar"], f"| **ORGANIZER FUND** ({len(f['members'])} sleeves) | {pct(h['cagr'])} | {h['max_dd']:.1%} | **{h['calmar']:.2f}** | "
                 f"{'yes' if h['g1_pass'] else 'NO'} | {h['trades_per_week']:.1f} | {f['dev']['calmar']:.2f} | {f['holdout_2x']['calmar']:.2f} | - | ok | "
                 + " ".join(f"{y}:{pct(v)}" for y, v in h["per_year"].items()) + " |"))
    rows.sort(key=lambda x: -x[0])
    L = [f"# Holdout leaderboard ({res['H'][:10]} -> {res['T'][:16]} UTC, official size = 20% dev drawdown)", "",
         "| entry | CAGR | max DD | Calmar | -35% gate | trades/wk | dev Calmar | 2x-cost Calmar | 5m-late Calmar | checks | per year |",
         "|---|---|---|---|---|---|---|---|---|---|---|"] + [r[1] for r in rows]
    L += ["", "Intrabar worst case (every held coin at its adverse wick at once) and gross-cap hits on the holdout:"]
    for e in sorted(res["entries"], key=lambda e: -e["holdout"]["calmar"]):
        ib = e["holdout"].get("intrabar", {})
        L.append(f"- {e['tag']}: intrabar max DD {ib.get('max_dd_intrabar', float('nan')):.1%}"
                 f"{' (WIPED by a wick)' if ib.get('wiped_intrabar') else ''}; closes at the 5x cap: {e['holdout']['capped_closes']}")
    (OUT / "LEADERBOARD.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
