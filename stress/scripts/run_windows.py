"""STRESS study 1: every frozen round-1 and round-2 entry through the latest 6 / 12 / 18 months, at 3 sizes.

Usage: run_windows.py            (runs the 40 workers, then the tables)
       run_windows.py --tables   (tables only, from finished worker files)
Outputs: stress/results/windows.csv (one row per entry x window x size) and stress/results/WINDOWS.md.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # stress
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
import opus  # noqa: F401,E402

import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from opus.benchmarks import btc_buy_hold, equal_weight  # noqa: E402
from opus.config import SIZES, T_DATA, WINDOWS  # noqa: E402
from opus.data import load_full  # noqa: E402
from opus.engine import backtest  # noqa: E402

PY = sys.executable
WDIR = ROOT / "results" / "weights"
OUT = ROOT / "results"
R2_DESIGN_END = pd.Timestamp("2025-12-16", tz="UTC")   # round-2 entries were built on data before this


def jobs():
    out = []
    for rnd, picks_path, base, prev_dir in (("r1", REPO / "picks.json", REPO, REPO / "r2/results/weights_r1"),
                                            ("r2", REPO / "r2/picks.json", REPO / "r2", REPO / "r2/results/weights")):
        for e in json.loads(picks_path.read_text())["entries"]:
            f = base / e["file"]
            now = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(f.parent.glob("*.py"))}
            changed = [k for k, v in e["hashes"].items() if now.get(k) != v]
            out.append({"round": rnd, "tag": f"{rnd}__{e['tag']}", "file": f, "contestant": e["contestant"],
                        "entry": e["entry"], "name": e["name"], "changed": changed,
                        "prev": prev_dir / f"{e['tag']}.full.weights.parquet"})
    return out


def run_parallel(cmds, n=3):
    procs, done = [], []
    cmds = list(cmds)
    while cmds or procs:
        while cmds and len(procs) < n:
            c = cmds.pop(0)
            procs.append((c, subprocess.Popen([str(x) for x in c], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
        for c, p in list(procs):
            if p.poll() is not None:
                txt = p.stdout.read()
                done.append((c, p.returncode, txt))
                procs.remove((c, p))
                print(f"DONE rc={p.returncode} {c[3]}", flush=True)
                if p.returncode:
                    print(txt[-1500:], flush=True)
        time.sleep(1)
    return done


def pct(x, d=0):
    return f"{x * 100:+.{d}f}%" if isinstance(x, (int, float)) and np.isfinite(x) else "n/a"


def tables(js):
    rows, info = [], {}
    for j in js:
        f = WDIR / f"{j['tag']}.json"
        if not f.exists():
            print("missing", j["tag"])
            continue
        d = json.loads(f.read_text())
        info[j["tag"]] = d
        for key, c in d["cells"].items():
            wn, size = key.split("|")
            rows.append({"round": j["round"], "tag": j["tag"], "name": j["name"], "contestant": j["contestant"],
                         "entry": j["entry"], "window": wn, "window_start": str(WINDOWS[wn].date()),
                         "size_dev_dd": int(size), "design_overlap": j["round"] == "r2" and WINDOWS[wn] < R2_DESIGN_END,
                         **c})
    df = pd.DataFrame(rows)
    bars = load_full()
    bench = {}
    for name, wf in (("BTC buy & hold", btc_buy_hold(bars)), ("Equal-weight basket", equal_weight(bars))):
        for wn, start in WINDOWS.items():
            m = backtest(wf, bars, start=start, rebalance="168h").metrics()
            bench[(name, wn)] = m
    df.to_csv(OUT / "windows.csv", index=False)

    # ---- summary at the middle size (20%): every entry, all three windows
    mid = df[df.size_dev_dd == 20].pivot_table(index=["tag", "name", "round"], columns="window",
                                                values=["total_return", "cagr", "max_dd", "calmar", "g1_pass"],
                                                aggfunc="first")
    wins = list(WINDOWS)
    summ = []
    for (tag, name, rnd), r in mid.iterrows():
        cal = [r[("calmar", w)] if np.isfinite(r[("calmar", w)]) else 0.0 for w in wins]   # no trades = 0, not infinity
        summ.append({"tag": tag, "name": name, "round": rnd, "worst_calmar": min(cal), "mean_calmar": float(np.mean(cal)),
                     "all_up": all(r[("total_return", w)] > 0 for w in wins),
                     **{f"{w}_{k}": r[(k, w)] for w in wins for k in ("total_return", "cagr", "max_dd", "calmar", "g1_pass")}})
    S = pd.DataFrame(summ).sort_values(["worst_calmar", "mean_calmar"], ascending=False)
    L = [f"# Stress study 1: latest 6 / 12 / 18 months, every frozen entry",
         "",
         f"T = {T_DATA} (close of the newest 5m bar). Windows start: " + ", ".join(f"{w} {WINDOWS[w].date()}" for w in wins) + ".",
         "Each size is fixed on 2020-01-01 -> window start only (the constant that gave that max drawdown there); the account starts "
         "fresh at the window start. Costs 10 bps per fill + funding. Round-1 entries were built on data to 2023-12-31; round-2 "
         "entries on data to 2025-12-15, so their 18-month window overlaps 6 months of their design data (marked *).",
         "",
         "## All entries at the middle size (20% drawdown before the window), ranked by their worst window",
         "",
         "| # | entry | round | 6m return | 6m DD | 6m Calmar | 12m return | 12m DD | 12m Calmar | 18m return | 18m DD | 18m Calmar | worst Calmar | up in all 3 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, (_, r) in enumerate(S.iterrows(), 1):
        star = "*" if r["round"] == "r2" else ""
        L.append(f"| {i} | {r['name']} ({r['tag'].split('__', 1)[1].replace('__strategy_', ' ')}) | {r['round'].upper()} | "
                 + " | ".join("flat (no trades) | 0% | n/a" if r[f"{w}_max_dd"] == 0 and abs(r[f"{w}_total_return"]) < 1e-12 else
                              f"{pct(r[f'{w}_total_return'])} | {r[f'{w}_max_dd'] * 100:.0f}%{'' if r[f'{w}_g1_pass'] else ' FAIL'} | "
                              f"{r[f'{w}_calmar']:.2f}{star if w == '18m' else ''}" for w in wins)
                 + f" | {r['worst_calmar']:.2f} | {'yes' if r['all_up'] else 'no'} |")
    for name in ("BTC buy & hold", "Equal-weight basket"):
        L.append(f"| - | {name} (benchmark, 1x) | - | "
                 + " | ".join(f"{pct(bench[(name, w)]['total_return'])} | {bench[(name, w)]['max_dd'] * 100:.0f}%"
                              f"{'' if bench[(name, w)]['g1_pass'] else ' FAIL'} | {bench[(name, w)]['calmar']:.2f}" for w in wins)
                 + " | - | - |")

    # ---- what the size knob does
    L += ["", "## The size knob (15 / 20 / 25% drawdown before the window)", "",
          "| window | size | median return | median max DD | entries up | entries failing -35% |", "|---|---|---|---|---|---|"]
    for w in wins:
        for s in SIZES:
            x = df[(df.window == w) & (df.size_dev_dd == int(round(s * 100)))]
            L.append(f"| {w} | {int(round(s * 100))}% | {pct(x.total_return.median())} | {x.max_dd.median() * 100:.0f}% | "
                     f"{int((x.total_return > 0).sum())} of {len(x)} | {int((~x.g1_pass.astype(bool)).sum())} |")

    # ---- full grid for the top 10 by worst window
    L += ["", "## Top 10: every window x size (return / max drawdown)", "",
          "| entry | " + " | ".join(f"{w} {int(round(s * 100))}%" for w in wins for s in SIZES) + " |",
          "|---|" + "---|" * (len(wins) * len(SIZES))]
    for _, r in S.head(10).iterrows():
        cells = []
        for w in wins:
            for s in SIZES:
                c = df[(df.tag == r["tag"]) & (df.window == w) & (df.size_dev_dd == int(round(s * 100)))].iloc[0]
                cells.append(f"{pct(c.total_return)} / {c.max_dd * 100:.0f}%{'' if c.g1_pass else ' FAIL'}")
        L.append(f"| {r['name']} | " + " | ".join(cells) + " |")

    # ---- proofs
    same = [t for t, d in info.items() if d.get("same_as_before")]
    diff = {t: d.get("first_diff") for t, d in info.items() if d.get("same_as_before") is False}
    L += ["", "## Checks", "",
          f"- Frozen code: every entry's files match the hashes recorded at its freeze: "
          f"{'yes' if not any(j['changed'] for j in js) else 'NO: ' + str([j['tag'] for j in js if j['changed']])}.",
          f"- Same weights as the round-2 unseal run on every shared bar (data to 2026-12-16 21:30): {len(same)} of {len(info)} entries."]
    for t, d in diff.items():
        L.append(f"  - {t}: first difference at {d['time']} ({d['coin']}: {d['before']:.4f} -> {d['now']:.4f}; {d['n_diff']} cells)")
    (OUT / "WINDOWS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    js = jobs()
    bad = [j["tag"] for j in js if j["changed"]]
    if bad:
        print("WARNING: files changed since the freeze:", bad)
    if "--tables" not in sys.argv:
        WDIR.mkdir(parents=True, exist_ok=True)
        todo = [j for j in js if not (WDIR / f"{j['tag']}.json").exists()]
        print(f"{len(js)} entries, {len(todo)} to run", flush=True)
        run_parallel([[PY, ROOT / "scripts" / "windows_worker.py", j["file"], j["tag"],
                       j["prev"] if j["prev"].exists() else "-", WDIR] for j in todo], n=3)
    tables(js)


if __name__ == "__main__":
    main()
