"""Build report/index.html from the holdout results (static tables + small inline SVG charts).

Usage: make_report.py [results_dir] [out_html]     defaults: results/  report/index.html
Plain-word explanations come from report/explain.json: {tag: {"title":..., "how":..., "why":...}}.
"""
import html
import json
import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "report" / "index.html"
EXPLAIN = ROOT / "report" / "explain.json"

res = json.loads((RES / "holdout.json").read_text())
navh = pd.read_csv(RES / "nav_holdout_daily.csv", index_col=0, parse_dates=True)
navc = pd.read_csv(RES / "nav_continuous_daily.csv", index_col=0, parse_dates=True)
explain = json.loads(EXPLAIN.read_text(encoding="utf-8")) if EXPLAIN.exists() else {}
CONTESTANT = {"trend": "Trend", "revert": "Revert", "clock": "Clock", "cross": "Cross", "breakout": "Breakout",
              "flow": "Flow", "ml": "ML", "zoo": "Zoo"}


def esc(x):
    return html.escape(str(x))


def pct(x, d=1, sign=True):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "n/a"
    return f"{x * 100:+.{d}f}%" if sign else f"{x * 100:.{d}f}%"


def num(x, d=2):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "n/a"
    return f"{x:.{d}f}"


def ok(e):
    return bool(e["valid_dev"]) and bool(e["dev_consistency_pass"])


entries = sorted(res["entries"], key=lambda e: (not ok(e), -e["holdout"]["calmar"]))
valid = [e for e in entries if ok(e)]
winner = valid[0] if valid else entries[0]
fund = res["fund"]
bench = res["benchmarks"]
T = res["T"][:16]

# ---------------------------------------------------------------- leaderboard rows
board = []
for e in valid:
    board.append(("entry", e["holdout"]["calmar"], e))
board.append(("fund", fund["holdout"]["calmar"], fund))
for name, b in bench.items():
    board.append(("bench", b["holdout"]["calmar"], {"name": name, **b}))
board.sort(key=lambda r: -r[1])

rows_html = []
place = 0
for kind, cal, e in board:
    h = e["holdout"]
    if kind == "entry":
        place += 1
        label = f'<span class="nm">{esc(e["name"])}</span><span class="who">{esc(CONTESTANT.get(e["contestant"], e["contestant"]))} &middot; {esc(e["entry"].replace("strategy_", ""))}</span>'
        pl = f'<span class="place{" first" if place == 1 else ""}">{place}</span>'
        devc = num(e["dev"]["calmar"])
        tpw = num(h["trades_per_week"], 1)
        cls = "row-entry" + (" row-first" if place == 1 else "")
    elif kind == "fund":
        label = f'<span class="nm">Opus fund</span><span class="who">organizer &middot; {len(e["members"])} sleeve{"s" if len(e["members"]) != 1 else ""}, chosen on 2020-23 only</span>'
        pl = '<span class="place fund">F</span>'
        devc = num(e["dev"]["calmar"])
        tpw = num(h["trades_per_week"], 1)
        cls = "row-fund"
    else:
        label = f'<span class="nm">{esc(e["name"])}</span><span class="who">benchmark &middot; 1x, funding paid</span>'
        pl = '<span class="place bench">B</span>'
        devc = num(e["continuous"]["calmar"]) if False else "&ndash;"
        tpw = "&ndash;"
        cls = "row-bench"
    gate = '<span class="pill good">pass</span>' if h["g1_pass"] else '<span class="pill bad">fail</span>'
    rows_html.append(
        f'<tr class="{cls}"><td>{pl}</td><td class="lab">{label}</td><td class="n cal">{num(h["calmar"])}</td>'
        f'<td class="n">{pct(h["cagr"])}</td><td class="n">{pct(h["max_dd"], sign=False)}</td>'
        f'<td>{gate}</td><td class="n">{tpw}</td>'
        f'<td class="n dim">{devc}</td><td class="n">{pct(h["total_return"], 0)}</td></tr>')

dq = [e for e in entries if not ok(e)]
dq_html = ""
if dq:
    dq_html = "<p class='note'>Disqualified before ranking: " + "; ".join(
        f"{esc(e['name'])} ({'look-ahead or validation failure' if not e['valid_dev'] else 'dev weights changed once the holdout existed'})" for e in dq) + ".</p>"

# ---------------------------------------------------------------- per-year heat table
years = sorted({y for e in valid for y in e["continuous"]["per_year"]} | {y for y in fund["continuous"]["per_year"]})


def heat_cell(v, dev):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return '<td class="hc">&ndash;</td>'
    mag = min(abs(v) / 1.0, 1.0) ** 0.6
    var = "--pos" if v >= 0 else "--neg"
    return (f'<td class="hc{" devy" if dev else ""}" style="--m:{mag * 70:.0f}%;--c:var({var})">{pct(v, 0)}</td>')


H_YEAR = res["H"][:4]
yr_head = "".join(f'<th class="n{" devy" if y < H_YEAR else ""}">{y}{"<br><small>dev</small>" if y < H_YEAR else "<br><small>unseen</small>"}</th>' for y in years)
yr_rows = []
# the fund's sleeves are never rebalanced, so its unseen years come from the 2024 fresh start (as on the leaderboard);
# a single account is scale-free, so the entries' continuous per-year numbers equal their fresh-start ones
fund_years = {y: v for y, v in fund["continuous"]["per_year"].items() if y < H_YEAR}
fund_years.update(fund["holdout"]["per_year"])
for name, per in ([("Opus fund", fund_years)]
                  + [(e["name"], e["continuous"]["per_year"]) for e in valid]
                  + [(n, b["continuous"]["per_year"]) for n, b in bench.items()]):
    yr_rows.append(f'<tr><td class="lab"><span class="nm">{esc(name)}</span></td>' + "".join(heat_cell(per.get(y), y < H_YEAR) for y in years) + "</tr>")

# ---------------------------------------------------------------- explanations
cards = []
best_per_contestant = []                      # one card per idea: the best entry of each of the top 3 contestants
for e in valid:
    if e["contestant"] not in {b["contestant"] for b in best_per_contestant}:
        best_per_contestant.append(e)
for e in best_per_contestant[:3]:
    x = explain.get(e["tag"], {})
    h = e["holdout"]
    cards.append(
        f'<article class="card"><h3>{esc(x.get("title", e["name"]))}</h3>'
        f'<p class="meta">{esc(CONTESTANT.get(e["contestant"], e["contestant"]))} &middot; unseen years {pct(h["cagr"])} a year, max drawdown {pct(h["max_dd"], sign=False)}, Calmar {num(h["calmar"])}</p>'
        f'<p>{esc(x.get("how", e.get("name")))}</p>'
        + (f'<p class="why">{esc(x["why"])}</p>' if x.get("why") else "") + "</article>")
fx = explain.get("FUND", {})
fund_card = (f'<article class="card fundcard"><h3>Opus fund</h3><p class="meta">{len(fund["members"])} sleeve{"s" if len(fund["members"]) != 1 else ""}, equal budgets, never rebalanced, '
             f'one size constant fixed on 2020-23</p><p>{esc(fx.get("how", ", ".join(fund["members"])))}</p>'
             + (f'<p class="why">{esc(fx["why"])}</p>' if fx.get("why") else "") + "</article>")
lx = explain.get("LOST")
if lx:
    fund_card += (f'<article class="card"><h3>{esc(lx["title"])}</h3><p>{esc(lx["how"])}</p>'
                  + (f'<p class="why">{esc(lx["why"])}</p>' if lx.get("why") else "") + "</article>")


# ---------------------------------------------------------------- chart data
def series_json(nav):
    nav = nav.dropna(how="all")
    base = nav.iloc[0]
    g = (nav / base).round(5)
    return {"dates": [d.strftime("%Y-%m-%d") for d in g.index],
            "s": {c: [None if not math.isfinite(v) else v for v in g[c].tolist()] for c in g.columns}}


labels = {e["tag"]: e["name"] for e in entries}
labels.update({"FUND": "Opus fund", **{n: n for n in bench}})
data = {"H": res["H"][:10], "T": T, "winner": winner["tag"], "labels": labels,
        "entries": [e["tag"] for e in valid],
        "hold": series_json(navh), "cont": series_json(navc)}

fund_final = fund["holdout"]["final_nav"]
win_final = winner["holdout"]["final_nav"]
btc_final = bench["BTC buy & hold"]["holdout"]["final_nav"]

TEMPLATE = (ROOT / "scripts" / "report_template.html").read_text(encoding="utf-8")
page = (TEMPLATE
        .replace("__ROWS__", "\n".join(rows_html))
        .replace("__DQ__", dq_html)
        .replace("__YEARHEAD__", yr_head)
        .replace("__YEARROWS__", "\n".join(yr_rows))
        .replace("__CARDS__", "\n".join(cards) + fund_card)
        .replace("__H__", res["H"][:10])
        .replace("__T__", T)
        .replace("__N_ENTRIES__", str(len(entries)))
        .replace("__N_VALID__", str(len(valid)))
        .replace("__WIN_NAME__", esc(winner["name"]))
        .replace("__WIN_CAL__", num(winner["holdout"]["calmar"]))
        .replace("__FUND_CAGR__", pct(fund["holdout"]["cagr"]))
        .replace("__FUND_DD__", pct(fund["holdout"]["max_dd"], sign=False))
        .replace("__FUND_CAL__", num(fund["holdout"]["calmar"]))
        .replace("__DOLLARS__", f"$100,000 started on {res['H'][:10]} ended at ${fund_final:,.0f} in the Opus fund, "
                                f"${win_final:,.0f} in the top entry and ${btc_final:,.0f} in BTC buy & hold ({T} UTC).")
        .replace("__DATA__", json.dumps(data, separators=(",", ":"))))
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(page, encoding="utf-8")
print(f"wrote {OUT} ({len(page) / 1e6:.2f} MB)")
