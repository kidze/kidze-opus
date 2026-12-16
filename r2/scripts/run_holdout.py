"""ROUND 2 organizer: the ONE read of the holdout (H = 2025-12-16 -> T).

Refuses unless r2/PICKS.md and r2/picks.json are committed and every entry folder still hashes as frozen.
Then copies the full data in, runs every frozen entry on it in its own process (with the dev-consistency
proof), runs the 24 frozen ROUND-1 entries on the same data as reference rows, and scores:
official size, 2x cost, 5-minute-late fills, as submitted, the months after the AI cutoff, other sizes
(dev drawdown 15/25/30%), the continuous 2020 -> T view, benchmarks, the organizer's fund, and the
positions each strategy holds at T.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # r2
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
import opus  # noqa: F401,E402

import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from opus.benchmarks import btc_buy_hold, equal_weight  # noqa: E402
from opus.config import AI_CUTOFF, DEV_START, FEE_STRESS, FULL_DIR, H  # noqa: E402
from opus.data import load_full  # noqa: E402
from opus.engine import backtest  # noqa: E402
from opus.portfolio import fund_metrics, scale_fund_for_dd  # noqa: E402
from opus.risk import intrabar_worst  # noqa: E402
from opus.sizing import scale_for_dd  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from build_picks import run_parallel  # noqa: E402

PY = sys.executable
WDIR = ROOT / "results" / "weights"
W1DIR = ROOT / "results" / "weights_r1"
OUT = ROOT / "results"
SIZES = (0.15, 0.20, 0.25, 0.30)


def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True).stdout.strip()


def daily(nav):
    return nav.resample("1D", closed="right", label="right").last()


def short(m):
    keys = ("cagr", "max_dd", "calmar", "sharpe", "sortino", "total_return", "final_nav", "g1_pass", "n_trades",
            "trades_per_week", "profit_factor", "win_rate", "avg_hold_hours", "long_share", "exposure", "avg_gross",
            "fees_paid", "funding_paid", "pct_months_up", "worst_month", "best_month", "longest_dd_days",
            "capped_closes", "per_year", "blown")
    return {k: m.get(k) for k in keys}


def main():
    global OUT, WDIR, W1DIR
    dry = "--dry-dev" in sys.argv   # code-path test on DEV data only: 'holdout' = 2025, nothing sealed is read
    if dry:
        OUT = Path(sys.argv[sys.argv.index("--dry-dev") + 1])
        WDIR, W1DIR = OUT / "results" / "weights", OUT / "results" / "weights_r1"
        picks = json.loads((OUT / "picks.json").read_text())
        return evaluate(picks, dry=True)
    if git("status", "--porcelain", "r2/PICKS.md", "r2/picks.json") or not git("log", "-1", "--format=%H", "--", "r2/PICKS.md"):
        sys.exit("refusing: r2/PICKS.md / r2/picks.json must be committed first")
    picks = json.loads((ROOT / "picks.json").read_text())
    for e in picks["entries"]:
        folder = (ROOT / e["file"]).parent
        now = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.glob("*.py"))}
        if any(now.get(k) != v for k, v in e["hashes"].items()):
            sys.exit(f"refusing: files changed since the freeze in {folder}")
    if not (FULL_DIR / "MANIFEST.json").exists():
        subprocess.run([PY, ROOT / "scripts" / "prepare_data.py", "full"], check=True, capture_output=True)
    run_parallel([[PY, ROOT / "scripts" / "entry_worker.py", ROOT / e["file"], "full", WDIR] for e in picks["entries"]], n=3)
    r1 = json.loads((REPO / "picks.json").read_text())
    run_parallel([[PY, ROOT / "scripts" / "entry_worker.py", REPO / e["file"], "full", W1DIR] for e in r1["entries"]], n=3)
    evaluate(picks, dry=False)


def entry_block(w, bars, s, reb, start, cutoff, with_sizes, dev_end):
    r_off = backtest(w, bars, start=start, scale=s, rebalance=reb)
    m = short(r_off.metrics())
    m["intrabar"] = intrabar_worst(r_off, bars)
    out = {"holdout": m,
           "holdout_2x": short(backtest(w, bars, start=start, scale=s, rebalance=reb, fee=FEE_STRESS).metrics()),
           "holdout_late": short(backtest(w.shift(1).fillna(0.0), bars, start=start, scale=s, rebalance=reb).metrics()),
           "holdout_as_submitted": short(backtest(w, bars, start=start, scale=1.0, rebalance=reb).metrics()),
           "after_ai_cutoff": short(backtest(w, bars, start=cutoff, scale=s, rebalance=reb).metrics()),
           "continuous": short(backtest(w, bars, start=DEV_START, scale=s, rebalance=reb).metrics()),
           "positions_at_T": {c: round(float(v) * s, 4) for c, v in w.iloc[-1].fillna(0.0).items()},
           "_nav": r_off.nav}
    if with_sizes:
        sz = {}
        for t in SIZES:   # 20% = the frozen official scale; the others found the same way on the dev window
            st = s if t == 0.20 else scale_for_dd(w, bars, target=t, start=DEV_START, end=dev_end, rebalance=reb)
            mm = backtest(w, bars, start=start, scale=st, rebalance=reb).metrics()
            sz[f"{int(t * 100)}"] = {"scale": st, "cagr": mm["cagr"], "max_dd": mm["max_dd"], "calmar": mm["calmar"],
                                     "g1_pass": mm["g1_pass"], "final_nav": mm["final_nav"]}
        out["sizes"] = sz
    return out


def evaluate(picks, dry):
    global H
    if dry:
        from opus.data import load_dev
        bars = load_dev()
        H = pd.Timestamp("2025-01-01", tz="UTC")
        cutoff = pd.Timestamp("2025-07-01", tz="UTC")
        mode = "dev"
    else:
        bars = load_full()
        cutoff = AI_CUTOFF
        mode = "full"
    T = bars.index[-1] + pd.Timedelta("5min")
    res = {"T": str(T), "H": str(H), "ai_cutoff": str(cutoff), "entries": [], "round1": [], "benchmarks": {}, "fund": {}}
    nav_h, nav_c = {}, {}
    comps = {}
    for e in picks["entries"]:
        tag = e["tag"]
        w = pd.read_parquet(WDIR / f"{tag}.{mode}.weights.parquet")
        info = json.loads((WDIR / f"{tag}.{mode}.json").read_text())
        s, reb = e["official_scale"], e["rebalance"]
        b = entry_block(w, bars, s, reb, H, cutoff, True, H)
        nav_h[tag] = daily(b.pop("_nav"))
        nav_c[tag] = daily(backtest(w, bars, start=DEV_START, scale=s, rebalance=reb).nav)
        comps[tag] = {"name": tag, "weights": w, "scale": s, "rebalance": reb}
        res["entries"].append({"tag": tag, "name": e["name"], "contestant": e["contestant"], "entry": e["entry"],
                               "description": e["description"], "valid_dev": e["checks"]["valid"],
                               "dev_consistency_pass": info.get("dev_consistency_pass") if not dry else True,
                               "dev_consistency_first_diff": info.get("dev_consistency_first_diff"),
                               "official_scale": s, "rebalance": reb, "dev": e["dev"],
                               "dev_recent_calmar": e["dev_recent_calmar"], "forward_score": e["forward_score"],
                               "pass_rule": e["pass_all"], **b})
    # round-1 frozen entries as reference rows (their own round-1 official sizes)
    r1p = REPO / "picks.json"
    r1w = {}
    if r1p.exists():
        r1 = json.loads(r1p.read_text())
        for e in r1["entries"]:
            f = W1DIR / f"{e['tag']}.{mode}.weights.parquet"
            if not f.exists():
                continue
            w = pd.read_parquet(f)
            r1w[e["tag"]] = {"name": "r1:" + e["tag"], "weights": w, "scale": e["official_scale"], "rebalance": e["rebalance"]}
            b = entry_block(w, bars, e["official_scale"], e["rebalance"], H, cutoff, False, H)
            nav = b.pop("_nav")
            res["round1"].append({"tag": "r1:" + e["tag"], "name": e["name"], "contestant": e["contestant"],
                                  "entry": e["entry"], "official_scale": e["official_scale"], **b})
            nav_h["r1:" + e["tag"]] = daily(nav)
        f1 = r1["fund"]
        if all(t in r1w for t in f1["members"]):   # round 1's fund exactly as frozen (its members, k, budgets)
            m1 = [dict(r1w[t], alloc=f1["alloc"]) for t in f1["members"]]
            h1, n1 = fund_metrics(m1, bars, f1["k"], start=H)
            a1, _ = fund_metrics(m1, bars, f1["k"], start=cutoff)
            res["round1_fund"] = {"members": f1["members"], "k": f1["k"], "holdout": h1, "after_ai_cutoff": a1}
            nav_h["R1 FUND"] = daily(n1)
        res["round1_frozen_at_local"] = r1.get("frozen_at_local")
    for name, wf, reb in (("BTC buy & hold", btc_buy_hold(bars), "168h"), ("Equal-weight basket", equal_weight(bars), "168h")):
        r = backtest(wf, bars, start=H, rebalance=reb)
        rc = backtest(wf, bars, start=DEV_START, rebalance=reb)
        ra = backtest(wf, bars, start=cutoff, rebalance=reb)
        rd = backtest(wf, bars, start=DEV_START, end=H, rebalance=reb)
        res["benchmarks"][name] = {"holdout": short(r.metrics()), "continuous": short(rc.metrics()),
                                   "after_ai_cutoff": short(ra.metrics()), "dev": short(rd.metrics())}
        nav_h[name], nav_c[name] = daily(r.nav), daily(rc.nav)
    f = picks["fund"]
    members = [dict(comps[t], alloc=f["alloc"]) for t in f["members"]]
    fm, fnav = fund_metrics(members, bars, f["k"], start=H)
    fm2, _ = fund_metrics(members, bars, f["k"], start=H, fee=FEE_STRESS)
    fmc, fnavc = fund_metrics(members, bars, f["k"], start=DEV_START)
    fma, _ = fund_metrics(members, bars, f["k"], start=cutoff)
    pos = {}
    for m in members:   # positions at T as a fraction of the WHOLE fund (sleeve budgets at their start shares)
        for c, v in m["weights"].iloc[-1].fillna(0.0).items():
            pos[c] = pos.get(c, 0.0) + float(v) * m["scale"] * f["k"] * m["alloc"]
    fsz = {}
    for t in SIZES:   # the fund at other sizes: k found on the dev window (2020 -> H) for each dev drawdown
        kt = f["k"] if t == 0.20 else scale_fund_for_dd(members, bars, target=t, start=DEV_START, end=H)
        mt, _ = fund_metrics(members, bars, kt, start=H)
        fsz[f"{int(t * 100)}"] = {"k": kt, "cagr": mt["cagr"], "max_dd": mt["max_dd"], "calmar": mt["calmar"],
                                  "g1_pass": mt["g1_pass"], "final_nav": mt["final_nav"]}
    res["fund"] = {"members": f["members"], "k": f["k"], "alloc": f["alloc"], "dev": f["dev"], "holdout": fm,
                   "holdout_2x": fm2, "continuous": fmc, "after_ai_cutoff": fma, "sizes": fsz,
                   "positions_at_T_start_shares": {c: round(v, 4) for c, v in pos.items()}}
    nav_h["FUND"], nav_c["FUND"] = daily(fnav), daily(fnavc)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "holdout.json").write_text(json.dumps(res, indent=1, default=str))
    pd.DataFrame(nav_h).to_csv(OUT / "nav_holdout_daily.csv")
    pd.DataFrame(nav_c).to_csv(OUT / "nav_continuous_daily.csv")
    write_board(res)


def pct(x):
    return f"{x:+.1%}" if isinstance(x, (int, float)) and np.isfinite(x) else "n/a"


def write_board(res):
    rows = []
    for e in res["entries"]:
        h, a = e["holdout"], e["after_ai_cutoff"]
        ok = e["valid_dev"] and e["dev_consistency_pass"]
        rows.append((h["calmar"] if ok else -99,
                     f"| {e['tag']} | {pct(h['cagr'])} | {h['max_dd']:.1%} | **{h['calmar']:.2f}** | {'yes' if h['g1_pass'] else 'NO'} | "
                     f"{h['trades_per_week']:.1f} | {e['dev']['calmar']:.2f} | {e['dev_recent_calmar']:.2f} | "
                     f"{e['holdout_2x']['calmar']:.2f} | {e['holdout_late']['calmar']:.2f} | {pct(a['total_return'])} | "
                     f"{'ok' if ok else 'DISQUALIFIED'} |"))
    for e in res["round1"]:
        h, a = e["holdout"], e["after_ai_cutoff"]
        rows.append((h["calmar"], f"| {e['tag']} (round 1, frozen {str(res.get('round1_frozen_at_local'))[:10]}) | {pct(h['cagr'])} | {h['max_dd']:.1%} | {h['calmar']:.2f} | "
                     f"{'yes' if h['g1_pass'] else 'NO'} | {h['trades_per_week']:.1f} | - | - | {e['holdout_2x']['calmar']:.2f} | "
                     f"{e['holdout_late']['calmar']:.2f} | {pct(a['total_return'])} | reference |"))
    if res.get("round1_fund"):
        h, a = res["round1_fund"]["holdout"], res["round1_fund"]["after_ai_cutoff"]
        rows.append((h["calmar"], f"| ROUND-1 FUND as frozen ({len(res['round1_fund']['members'])} sleeves) | {pct(h['cagr'])} | {h['max_dd']:.1%} | "
                     f"{h['calmar']:.2f} | {'yes' if h['g1_pass'] else 'NO'} | {h['trades_per_week']:.1f} | - | - | - | - | {pct(a['total_return'])} | reference |"))
    for name, b in res["benchmarks"].items():
        h, a = b["holdout"], b["after_ai_cutoff"]
        rows.append((h["calmar"], f"| {name} (benchmark, 1x) | {pct(h['cagr'])} | {h['max_dd']:.1%} | {h['calmar']:.2f} | "
                     f"{'yes' if h['g1_pass'] else 'NO'} | - | - | - | - | - | {pct(a['total_return'])} | - |"))
    f = res["fund"]
    h, a = f["holdout"], f["after_ai_cutoff"]
    rows.append((h["calmar"], f"| **ORGANIZER FUND** ({len(f['members'])} sleeves) | {pct(h['cagr'])} | {h['max_dd']:.1%} | **{h['calmar']:.2f}** | "
                 f"{'yes' if h['g1_pass'] else 'NO'} | {h['trades_per_week']:.1f} | {f['dev']['calmar']:.2f} | - | {f['holdout_2x']['calmar']:.2f} | - | "
                 f"{pct(a['total_return'])} | ok |"))
    rows.sort(key=lambda x: -x[0])
    L = [f"# Round 2 holdout leaderboard ({res['H'][:10]} -> {res['T'][:16]} UTC, official size = 20% dev drawdown)", "",
         "| entry | CAGR | max DD | Calmar | -35% gate | trades/wk | dev Calmar | recent dev Calmar | 2x-cost Calmar | 5m-late Calmar | return after AI cutoff | checks |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"] + [r[1] for r in rows]
    L += ["", "Sizes (holdout at the scale that gives dev max drawdown 15/20/25/30%):"]
    for e in sorted(res["entries"], key=lambda e: -e["holdout"]["calmar"])[:8]:
        L.append(f"- {e['tag']}: " + "; ".join(f"dev DD {k}% -> CAGR {pct(v['cagr'])}, DD {v['max_dd']:.1%}"
                                              for k, v in e["sizes"].items()))
    L.append("- FUND: " + "; ".join(f"dev DD {k}% -> CAGR {pct(v['cagr'])}, DD {v['max_dd']:.1%}"
                                    for k, v in res["fund"]["sizes"].items()))
    L += ["", "Intrabar worst case and gross-cap hits on the holdout:"]
    for e in sorted(res["entries"], key=lambda e: -e["holdout"]["calmar"]):
        ib = e["holdout"].get("intrabar", {})
        L.append(f"- {e['tag']}: intrabar max DD {ib.get('max_dd_intrabar', float('nan')):.1%}"
                 f"{' (WIPED by a wick)' if ib.get('wiped_intrabar') else ''}; closes at the 5x cap: {e['holdout']['capped_closes']}")
    (OUT / "LEADERBOARD.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
