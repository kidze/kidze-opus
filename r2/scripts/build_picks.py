"""ROUND 2 organizer: freeze the picks on DEV data only (never touches the holdout).

1. re-run validate_entry.py on every contestants/*/strategy_*.py (2 at a time, own processes)
2. dev weights of every entry (entry_worker.py dev)
3. apply the pre-registered fund rule (r2/SPEC.md) -> fund members, equal budgets, constant k
4. write r2/picks.json + r2/PICKS.md with a SHA-256 of every .py file in each entry's folder
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import opus  # noqa: F401,E402

import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from opus.config import FEE_PER_SIDE, FEE_STRESS, TARGET_DEV_DD  # noqa: E402
from opus.data import load_dev  # noqa: E402
from opus.engine import backtest  # noqa: E402
from opus.portfolio import fund_metrics, scale_fund_for_dd  # noqa: E402

PY = sys.executable
WDIR = ROOT / "results" / "weights"
DEV_YEARS = ("2020", "2021", "2022", "2023", "2024", "2025")


def folder_hashes(folder: Path) -> dict:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.glob("*.py"))}


def run_parallel(cmds, n=2):
    procs, out = [], []
    cmds = list(cmds)
    while cmds or procs:
        while cmds and len(procs) < n:
            c = cmds.pop(0)
            print("RUN", " ".join(str(x) for x in c[1:]), flush=True)
            procs.append((c, subprocess.Popen([str(x) for x in c], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
        for c, p in list(procs):
            if p.poll() is not None:
                txt = p.stdout.read()
                out.append((c, p.returncode, txt))
                procs.remove((c, p))
                print(f"DONE rc={p.returncode} {c[2]}", flush=True)
        time.sleep(1)
    return out


def fingerprint(entry: Path) -> str:
    """Code that decides an entry's numbers: every .py in its folder + the engine + the validator."""
    h = hashlib.sha256()
    files = sorted(entry.parent.glob("*.py")) + sorted((ROOT / "opus").glob("*.py")) + [ROOT / "scripts" / "validate_entry.py"]
    for f in files:
        h.update(f.name.encode())
        h.update(f.read_bytes())
    h.update(entry.name.encode())
    return h.hexdigest()


def fresh(entry: Path, vdir: Path) -> bool:
    tag = f"{entry.parent.name}__{entry.stem}"
    fp = vdir / f"{tag}.fp"
    return fp.exists() and (vdir / f"{tag}.card.json").exists() and fp.read_text() == fingerprint(entry)


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    global WDIR
    out_root = Path(arg("--out", str(ROOT)))  # tests write elsewhere; the real freeze writes the repo root
    WDIR = out_root / "results" / "weights"
    entries = sorted(e for e in ROOT.glob(arg("--glob", "contestants/*/strategy_*.py"))
                     if e.stem in ("strategy_primary", "strategy_alt1", "strategy_alt2"))  # drafts are not entries
    print(f"{len(entries)} entries")
    WDIR.mkdir(parents=True, exist_ok=True)
    vdir = out_root / "results" / "validated"
    vdir.mkdir(parents=True, exist_ok=True)
    only = arg("--validate-only", None)
    todo = [e for e in entries if (only is None or e.parent.name in only.split(","))]
    stale = [e for e in todo if not fresh(e, vdir)]
    print(f"validating {len(stale)} stale of {len(todo)} entries (my own re-run, fingerprinted)")
    fps = {e: fingerprint(e) for e in stale}
    res = run_parallel([[PY, ROOT / "scripts" / "validate_entry.py", e, 6] for e in stale], n=4)
    for c, rc, txt in res:
        e = Path(c[2])
        tag = f"{e.parent.name}__{e.stem}"
        card = e.with_suffix(".scorecard.json")
        if card.exists():
            (vdir / f"{tag}.card.json").write_text(card.read_text())
            (vdir / f"{tag}.fp").write_text(fps[e])
        (vdir / f"{tag}.log.txt").write_text(txt, encoding="utf-8")
    if only is not None:
        return
    wstale = [e for e in entries if not (WDIR / f"{e.parent.name}__{e.stem}.dev.fp").exists()
              or (WDIR / f"{e.parent.name}__{e.stem}.dev.fp").read_text() != fingerprint(e)]
    wfps = {e: fingerprint(e) for e in wstale}
    run_parallel([[PY, ROOT / "scripts" / "entry_worker.py", e, "dev", WDIR] for e in wstale], n=3)
    for e in wstale:
        (WDIR / f"{e.parent.name}__{e.stem}.dev.fp").write_text(wfps[e])

    bars = load_dev()
    rows, comps = [], {}
    for e in entries:
        tag = f"{e.parent.name}__{e.stem}"
        card_p = vdir / f"{tag}.card.json"
        if not card_p.exists() or not fresh(e, vdir):
            print("no fresh organizer scorecard:", e)
            continue
        card = json.loads(card_p.read_text())
        wp = WDIR / f"{tag}.dev.weights.parquet"
        if not wp.exists():
            print("no weights:", e)
            continue
        info = json.loads((WDIR / f"{tag}.dev.json").read_text())
        w = pd.read_parquet(wp)
        o, o2, ol = card["dev_official"], card["dev_official_2x_cost"], card["dev_official_filled_5min_late"]
        rc = card["dev_recent_calmar"]
        yrs_up = sum(1 for y in DEV_YEARS if o["per_year"].get(y, -1) > 0)
        ok = {
            "valid": card["pass"],
            "calmar>=0.8": o["calmar"] >= 0.8,
            "recent>=0.5": rc >= 0.5,
            "4of6years": yrs_up >= 4,
            "2x>=0.5": o2["calmar"] >= 0.5,
            "late>=70%": ol["calmar"] >= 0.7 * o["calmar"],
            "trades>=20": o["n_trades"] >= 20,
        }
        nav = backtest(w, bars, scale=card["official_scale"], rebalance=info["rebalance"]).nav
        daily = nav.resample("1D", closed="right", label="right").last().pct_change().dropna()
        comps[tag] = {"name": tag, "weights": w, "scale": card["official_scale"], "rebalance": info["rebalance"],
                      "daily": daily, "contestant": e.parent.name}
        rows.append({"tag": tag, "contestant": e.parent.name, "entry": e.stem, "name": card["name"],
                     "description": card["description"], "rebalance": info["rebalance"],
                     "official_scale": card["official_scale"], "pass_all": all(ok.values()), "checks": ok,
                     "dev": o, "dev_2x": o2, "dev_late": ol, "dev_as_submitted": card["dev_as_submitted"],
                     "dev_recent_calmar": rc, "dev_late_starts": card["dev_official_late_starts"],
                     "forward_score": 0.5 * (o["calmar"] + rc),
                     "years_up": yrs_up, "hashes": folder_hashes(e.parent), "file": str(e.relative_to(ROOT)),
                     "seconds_per_run": card.get("seconds_per_run")})
    df = pd.DataFrame(rows).sort_values("tag")
    cands = sorted([r for r in rows if r["pass_all"]], key=lambda r: -r["forward_score"])
    chosen = []
    for r in cands:
        if len(chosen) >= 6:
            break
        if sum(1 for c in chosen if c["contestant"] == r["contestant"]) >= 2:
            continue
        corr = [float(comps[r["tag"]]["daily"].corr(comps[c["tag"]]["daily"])) for c in chosen]
        if any(x > 0.7 for x in corr):
            continue
        chosen.append(r)
    fallback = False
    if not chosen:
        fallback = True
        prim = [r for r in rows if r["entry"] == "strategy_primary" and r["checks"]["valid"]]
        chosen = sorted(prim, key=lambda r: -r["forward_score"])[:1]
    members = [dict(comps[r["tag"]], alloc=1.0 / len(chosen)) for r in chosen]
    k = scale_fund_for_dd(members, bars, target=TARGET_DEV_DD)
    fm, fnav = fund_metrics(members, bars, k)
    fm2, _ = fund_metrics(members, bars, k, fee=FEE_STRESS)
    tags = [r["tag"] for r in rows]
    corr = pd.DataFrame({t: comps[t]["daily"] for t in tags}).corr().round(2)
    picks = {
        "frozen_at_local": time.strftime("%Y-%m-%d %H:%M:%S"),
        "rule": "r2/SPEC.md 'Organizer's fund rule'",
        "entries": [{k_: v for k_, v in r.items()} for r in rows],
        "fund": {"members": [r["tag"] for r in chosen], "alloc": 1.0 / len(chosen), "k": k, "fallback": fallback,
                 "dev": fm, "dev_2x": fm2},
        "dev_corr": corr.to_dict(),
    }
    (out_root / "picks.json").write_text(json.dumps(picks, indent=1, default=str))
    write_md(picks, df, out_root)
    print(f"fund members {picks['fund']['members']} k={k:.3f} dev CAGR {fm['cagr']:+.1%} DD {fm['max_dd']:.1%} Calmar {fm['calmar']:.2f}")


def pct(x):
    return f"{x:+.1%}" if isinstance(x, (int, float)) and np.isfinite(x) else "n/a"


def write_md(p, df, out_root):
    L = ["# ROUND 2 PICKS (frozen on dev data; the holdout is opened only after this file is pushed)", "",
         f"Frozen {p['frozen_at_local']} local. Rule: {p['rule']}. Official size = dev max drawdown 20%. "
         "Dev = 2020-01-01 -> 2025-12-16; recent = 2024-01-01 -> 2025-12-16.", "",
         "| entry | name | dev CAGR | dev maxDD | dev Calmar | recent Calmar | forward score | 2x-cost Calmar | 5m-late Calmar | trades/wk | yrs up | passes rule |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(p["entries"], key=lambda r: -r["forward_score"]):
        d = r["dev"]
        L.append(f"| {r['tag']} | {r['name']} | {pct(d['cagr'])} | {d['max_dd']:.1%} | {d['calmar']:.2f} | "
                 f"{r['dev_recent_calmar']:.2f} | {r['forward_score']:.2f} | "
                 f"{r['dev_2x']['calmar']:.2f} | {r['dev_late']['calmar']:.2f} | {d['trades_per_week']:.1f} | "
                 f"{r['years_up']}/6 | {'yes' if r['pass_all'] else 'no: ' + ', '.join(k for k, v in r['checks'].items() if not v)} |")
    f = p["fund"]
    L += ["", "## Organizer's fund (pre-registered rule, r2/SPEC.md)", "",
          f"Members (equal budgets {f['alloc']:.3f}, k = {f['k']:.4f}{', FALLBACK' if f['fallback'] else ''}): "
          + ", ".join(f["members"]), "",
          f"Dev: CAGR {pct(f['dev']['cagr'])}, max DD {f['dev']['max_dd']:.1%}, Calmar {f['dev']['calmar']:.2f}, "
          f"Sharpe {f['dev']['sharpe']:.2f}; at 2x cost Calmar {f['dev_2x']['calmar']:.2f}.", "",
          "Per year (dev): " + ", ".join(f"{y} {pct(v)}" for y, v in f["dev"]["per_year"].items()), "",
          "Every .py file in each entry's folder is hashed in picks.json; run_holdout.py refuses changed files."]
    (out_root / "PICKS.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
