"""Build r2/report/index.html from the round-2 holdout results (static tables + a small inline SVG chart).

Usage: make_report.py [results_dir] [out_html]     defaults: r2/results/  r2/report/index.html
Plain-word explanations come from r2/report/explain.json: {tag: {"title":..., "how":..., "why":...}, "FUND": ...}.
"""
import html
import json
import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]          # r2
RES = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "report" / "index.html"
EXPLAIN = ROOT / "report" / "explain.json"

res = json.loads((RES / "holdout.json").read_text())
navh = pd.read_csv(RES / "nav_holdout_daily.csv", index_col=0, parse_dates=True)
navc = pd.read_csv(RES / "nav_continuous_daily.csv", index_col=0, parse_dates=True)
explain = json.loads(EXPLAIN.read_text(encoding="utf-8")) if EXPLAIN.exists() else {}
CONTESTANT = {"trend": "Trend", "carry": "Carry", "macro": "Macro", "xsec": "Cross-section", "swing": "Swing",
              "adapt": "Adapt"}
R1_CONTESTANT = {"trend": "Trend", "revert": "Revert", "clock": "Clock", "cross": "Cross", "breakout": "Breakout",
                 "flow": "Flow", "ml": "ML", "zoo": "Zoo"}
COINS = ("btc", "eth", "sol", "xrp", "ada", "doge")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def esc(x):
    return html.escape(str(x))


def fin(x):
    return x is not None and not (isinstance(x, float) and not math.isfinite(x))


def pct(x, d=1, sign=True):
    if not fin(x):
        return "n/a"
    return f"{x * 100:+.{d}f}%" if sign else f"{x * 100:.{d}f}%"


def num(x, d=2):
    return f"{x:.{d}f}" if fin(x) else "n/a"


def ok(e):
    return bool(e["valid_dev"]) and bool(e["dev_consistency_pass"])


def gate(h):
    return '<span class="pill good">pass</span>' if h["g1_pass"] else '<span class="pill bad">fail</span>'


def who(e):
    return f'{esc(CONTESTANT.get(e["contestant"], e["contestant"]))} &middot; {esc(e["entry"].replace("strategy_", ""))}'


entries = sorted(res["entries"], key=lambda e: (not ok(e), -e["holdout"]["calmar"]))
valid = [e for e in entries if ok(e)]
winner = valid[0] if valid else entries[0]
fund = res["fund"]
bench = res["benchmarks"]
r1 = sorted(res.get("round1", []), key=lambda e: -e["holdout"]["calmar"])
r1f = res.get("round1_fund")
T = res["T"][:16]
R1_FROZEN = str(res.get("round1_frozen_at_local") or "")[:10]
cut = pd.Timestamp(res["ai_cutoff"])
CUT = f"{MONTHS[cut.month - 1]} {cut.day}"
H_DAY = pd.Timestamp(res["H"])
fund_name = "Opus fund"

# ---------------------------------------------------------------- leaderboard
board = [("entry", e["holdout"]["calmar"], e) for e in valid]
board.append(("fund", fund["holdout"]["calmar"], fund))
for name, b in bench.items():
    board.append(("bench", b["holdout"]["calmar"], {"name": name, **b}))
board.sort(key=lambda r: -r[1])
rows_html, place = [], 0
for kind, cal, e in board:
    h, a = e["holdout"], e["after_ai_cutoff"]
    if kind == "entry":
        place += 1
        label = f'<span class="nm">{esc(e["name"])}</span><span class="who">{who(e)}</span>'
        pl = f'<span class="place{" first" if place == 1 else ""}">{place}</span>'
        devc, recc, tpw = num(e["dev"]["calmar"]), num(e["dev_recent_calmar"]), num(h["trades_per_week"], 1)
        cls = "row-entry" + (" row-first" if place == 1 else "")
    elif kind == "fund":
        n = len(e["members"])
        label = (f'<span class="nm">{fund_name}</span><span class="who">organizer &middot; {n} sleeve{"s" if n != 1 else ""}, '
                 f'chosen on 2020-25 only</span>')
        pl = '<span class="place fund">F</span>'
        devc, recc, tpw = num(e["dev"]["calmar"]), "&ndash;", num(h["trades_per_week"], 1)
        cls = "row-fund"
    else:
        label = f'<span class="nm">{esc(e["name"])}</span><span class="who">benchmark &middot; 1x, funding paid</span>'
        pl = '<span class="place bench">B</span>'
        devc, recc, tpw = num(e["dev"]["calmar"]) if "dev" in e else "&ndash;", "&ndash;", "&ndash;"
        cls = "row-bench"
    rows_html.append(
        f'<tr class="{cls}"><td>{pl}</td><td class="lab">{label}</td><td class="n cal">{num(h["calmar"])}</td>'
        f'<td class="n">{pct(h["cagr"])}</td><td class="n">{pct(h["max_dd"], sign=False)}</td>'
        f'<td>{gate(h)}</td><td class="n">{tpw}</td>'
        f'<td class="n dim">{devc}</td><td class="n dim">{recc}</td><td class="n">{pct(a["total_return"], 0)}</td>'
        f'<td class="n">{pct(h["total_return"], 0)}</td></tr>')
dq = [e for e in entries if not ok(e)]
dq_html = ""
if dq:
    dq_html = "<p class='note'>Disqualified before ranking: " + "; ".join(
        f"{esc(e['name'])} ({'look-ahead or validation failure' if not e['valid_dev'] else 'its 2020-25 weights changed once the last 12 months existed'})"
        for e in dq) + ".</p>"

# ---------------------------------------------------------------- sizes vs the -35% limit
top_entries = []
for e in valid:                                    # best entry of each contestant, top 3
    if e["contestant"] not in {x["contestant"] for x in top_entries}:
        top_entries.append(e)
top_entries = top_entries[:3]


def size_row(name, sub, sizes, cls=""):
    cells = []
    for k in ("15", "20", "25", "30"):
        v = sizes.get(k)
        if not v:
            cells.append('<td class="n">&ndash;</td>')
            continue
        fail = not v["g1_pass"]
        cells.append(f'<td class="n{" off" if k == "20" else ""}{" fail" if fail else ""}"><b>{pct(v["cagr"], 0)}</b>'
                     f'<span>{pct(v["max_dd"], 0, sign=False)} DD{" &middot; fails" if fail else ""}</span></td>')
    return f'<tr class="{cls}"><td class="lab"><span class="nm">{name}</span><span class="who">{sub}</span></td>{"".join(cells)}</tr>'


size_rows = [size_row(fund_name, "organizer fund", fund["sizes"], "row-fund")]
size_rows += [size_row(esc(e["name"]), who(e), e["sizes"]) for e in top_entries]

# ---------------------------------------------------------------- positions at T
pos_cols = [(fund_name, fund["positions_at_T_start_shares"])] + [(e["name"], e["positions_at_T"]) for e in top_entries]
pick_r1 = [e for e in r1 if e["tag"] == explain.get("PICK_R1")]
if pick_r1:   # the round-1 entry the organizer recommends, at its round-1 official size
    pos_cols.append((pick_r1[0]["name"] + " (round 1)", pick_r1[0]["positions_at_T"]))
pos_head = "".join(f'<th class="n">{esc(n)}</th>' for n, _ in pos_cols)
pos_rows = []
for c in COINS:
    cells = []
    for _, p in pos_cols:
        v = p.get(c, 0.0) or 0.0
        kind = "long" if v > 0.0005 else "short" if v < -0.0005 else "flat"
        cells.append(f'<td class="n {kind}">{"flat" if kind == "flat" else pct(v, 0)}</td>')
    pos_rows.append(f'<tr><td class="lab"><span class="nm">{c.upper()}</span></td>{"".join(cells)}</tr>')
gross = [sum(abs(v or 0.0) for v in p.values()) for _, p in pos_cols]
pos_rows.append('<tr><td class="lab"><span class="nm">Total exposure</span></td>'
                + "".join(f'<td class="n">{pct(g, 0, sign=False)}</td>' for g in gross) + "</tr>")

# ---------------------------------------------------------------- round 1 on the same 12 months
r1_rows = []
if r1f:
    h, a = r1f["holdout"], r1f["after_ai_cutoff"]
    r1_rows.append(f'<tr class="row-r1fund"><td class="lab"><span class="nm">Round 1 fund</span><span class="who">{len(r1f["members"])} sleeves, as frozen</span></td>'
                   f'<td class="n cal">{num(h["calmar"])}</td><td class="n">{pct(h["cagr"])}</td><td class="n">{pct(h["max_dd"], sign=False)}</td>'
                   f'<td>{gate(h)}</td><td class="n">{pct(a["total_return"], 0)}</td><td class="n">{pct(h["total_return"], 0)}</td></tr>')
for e in r1:
    h, a = e["holdout"], e["after_ai_cutoff"]
    sub = f'round 1 &middot; {esc(R1_CONTESTANT.get(e["contestant"], e["contestant"]))} &middot; {esc(e["entry"].replace("strategy_", ""))}'
    r1_rows.append(f'<tr><td class="lab"><span class="nm">{esc(e["name"])}</span><span class="who">{sub}</span></td>'
                   f'<td class="n cal">{num(h["calmar"])}</td><td class="n">{pct(h["cagr"])}</td><td class="n">{pct(h["max_dd"], sign=False)}</td>'
                   f'<td>{gate(h)}</td><td class="n">{pct(a["total_return"], 0)}</td><td class="n">{pct(h["total_return"], 0)}</td></tr>')

# ---------------------------------------------------------------- year by year: dev years + the last 12 months
dev_years = sorted({y for e in valid for y in e["dev"]["per_year"]} | set(fund["dev"]["per_year"]))
dev_years = [y for y in dev_years if y >= "2020"]
last_dev = dev_years[-1] if dev_years else ""


def heat_cell(v, dev):
    if not fin(v):
        return '<td class="hc">&ndash;</td>'
    mag = min(abs(v) / 1.0, 1.0) ** 0.6
    var = "--pos" if v >= 0 else "--neg"
    return f'<td class="hc{" devy" if dev else ""}" style="--m:{mag * 70:.0f}%;--c:var({var})">{pct(v, 0)}</td>'


end_dev = H_DAY - pd.Timedelta("1D")
yr_head = "".join(f'<th class="n devy">{y}<br><small>{"to " + MONTHS[end_dev.month - 1] + " " + str(end_dev.day) if y == last_dev else "built on"}</small></th>'
                  for y in dev_years) + '<th class="n">Last 12<br><small>months</small></th>'
yr_rows = []
lines = ([(fund_name, fund["dev"]["per_year"], fund["holdout"]["total_return"])]
         + [(e["name"], e["dev"]["per_year"], e["holdout"]["total_return"]) for e in valid]
         + [(n, b["dev"]["per_year"], b["holdout"]["total_return"]) for n, b in bench.items() if "dev" in b])
for name, per, last in lines:
    yr_rows.append(f'<tr><td class="lab"><span class="nm">{esc(name)}</span></td>'
                   + "".join(heat_cell(per.get(y), True) for y in dev_years) + heat_cell(last, False) + "</tr>")

# ---------------------------------------------------------------- explanations
cards = []
for e in top_entries:
    x = explain.get(e["tag"], {})
    h = e["holdout"]
    cards.append(
        f'<article class="card"><h3>{esc(x.get("title", e["name"]))}</h3>'
        f'<p class="meta">{esc(CONTESTANT.get(e["contestant"], e["contestant"]))} &middot; last 12 months {pct(h["cagr"])} a year, '
        f'max drawdown {pct(h["max_dd"], sign=False)}, Calmar {num(h["calmar"])}</p>'
        f'<p>{esc(x.get("how", e.get("description", e["name"])))}</p>'
        + (f'<p class="why">{esc(x["why"])}</p>' if x.get("why") else "") + "</article>")
fx = explain.get("FUND", {})
n = len(fund["members"])
fund_card = (f'<article class="card fundcard"><h3>{fund_name}</h3><p class="meta">{n} sleeve{"s" if n != 1 else ""}, equal budgets, never rebalanced, '
             f'one size constant fixed on 2020-25</p><p>{esc(fx.get("how", ", ".join(fund["members"])))}</p>'
             + (f'<p class="why">{esc(fx["why"])}</p>' if fx.get("why") else "") + "</article>")
for key in ("NOTE", "LOST"):
    lx = explain.get(key)
    if lx:
        fund_card += (f'<article class="card"><h3>{esc(lx["title"])}</h3><p>{esc(lx["how"])}</p>'
                      + (f'<p class="why">{esc(lx["why"])}</p>' if lx.get("why") else "") + "</article>")


# ---------------------------------------------------------------- chart data
def series_json(nav):
    nav = nav.dropna(how="all")
    g = (nav / nav.iloc[0]).round(5)
    return {"dates": [d.strftime("%Y-%m-%d") for d in g.index],
            "s": {c: [None if not math.isfinite(v) else v for v in g[c].tolist()] for c in g.columns}}


keep_h = ["FUND", "R1 FUND", *bench] + [e["tag"] for e in valid]
keep_c = ["FUND", *bench] + [e["tag"] for e in valid]
labels = {e["tag"]: e["name"] for e in entries}
labels.update({"FUND": fund_name, "R1 FUND": "Round 1 fund", **{b: b for b in bench}})
data = {"H": res["H"][:10], "T": T, "cut": res["ai_cutoff"][:10], "winner": winner["tag"], "labels": labels, "entries": [e["tag"] for e in valid],
        "hold": series_json(navh[[c for c in keep_h if c in navh.columns]]),
        "cont": series_json(navc[[c for c in keep_c if c in navc.columns]])}

dollars = (f"$100,000 started on {res['H'][:10]} ended at ${fund['holdout']['final_nav']:,.0f} in the Opus fund, "
           f"${winner['holdout']['final_nav']:,.0f} in the top entry")
if r1f:
    dollars += f", ${r1f['holdout']['final_nav']:,.0f} in the round-1 fund"
dollars += f" and ${bench['BTC buy & hold']['holdout']['final_nav']:,.0f} in BTC buy & hold ({T} UTC)."

TEMPLATE = (ROOT / "scripts" / "report_template.html").read_text(encoding="utf-8")
page = (TEMPLATE
        .replace("__ROWS__", "\n".join(rows_html))
        .replace("__DQ__", dq_html)
        .replace("__SIZEROWS__", "\n".join(size_rows))
        .replace("__POSHEAD__", pos_head)
        .replace("__POSROWS__", "\n".join(pos_rows))
        .replace("__R1ROWS__", "\n".join(r1_rows))
        .replace("__YEARHEAD__", yr_head)
        .replace("__YEARROWS__", "\n".join(yr_rows))
        .replace("__CARDS__", "\n".join(cards) + fund_card)
        .replace("__CUT__", CUT)
        .replace("__R1_FROZEN__", R1_FROZEN)
        .replace("__H__", res["H"][:10])
        .replace("__T__", T)
        .replace("__N_ENTRIES__", str(len(entries)))
        .replace("__N_VALID__", str(len(valid)))
        .replace("__WIN_NAME__", esc(winner["name"]))
        .replace("__WIN_CAL__", num(winner["holdout"]["calmar"]))
        .replace("__FUND_CAGR__", pct(fund["holdout"]["cagr"]))
        .replace("__FUND_DD__", pct(fund["holdout"]["max_dd"], sign=False))
        .replace("__FUND_CAL__", num(fund["holdout"]["calmar"]))
        .replace("__DOLLARS__", dollars)
        .replace("__DATA__", json.dumps(data, separators=(",", ":"))))
left = [t for t in ("__ROWS__", "__SIZEROWS__", "__POSROWS__", "__R1ROWS__", "__CUT__", "__DATA__") if t in page]
assert not left, left
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(page, encoding="utf-8")
print(f"wrote {OUT} ({len(page) / 1e6:.2f} MB)")
