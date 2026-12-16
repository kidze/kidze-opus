# NOTES - what was tried (family: clock and calendar)

Lab = 2020-2022. 2023 was looked at repeatedly (first check of the near-final spec, each risk control, several variants), so it is a semi-clean check only.
Cost per round trip 20 bps; "net" below subtracts it.

## Dead ends (no edge after cost, or not stable)
- Mean return by hour-of-day / hour-of-week, 6 coins, per year: everything is within noise (best window t=2.9 of ~250 tests; sign flips by year).
- Event studies (-2h..+4h) around funding settlements (00/08/16), US cash open 9:30 ET and close 16:00 ET (DST computed from the fixed rules,
  `clocklib.py`), London open: flat, mean |move| < 5 bps beyond noise.
- Day-of-week and day-of-month means: dominated by the yearly trend, signs flip between years.
- Sign of previous N-hour move predicts next M hours (24 start hours x 5 x 3 windows): only the evening continuation survives (below).
- Short-term shock reversal (>=3-5 sigma 1-2h move, fade 2-8h): positive in 2020-21, ~0 in 2022, heavy-tailed; dropped.
- Midnight reversal (fade the 2-3h move into 00:00 UTC daily close/funding, hold 12h; real across BTC/ETH/alts 2019-22 at ~25-60 bps gross):
  standalone Calmar 0.6, adds nothing to the night book, -1% in 2023. Dropped.
- Morning (09-13 UTC) fade of the prior 4h move: net edge 10-30 bps before engine costs, negative in the engine. Dropped.
- Afternoon momentum entries at 10-14 UTC: gross edge exists but DD -40..-50% standalone; combining lowers Calmar. Dropped.
- Volatility scaling of the weights: lowered Calmar (momentum edge is larger in high-vol phases).
- Convex/linear z-scaling of position size: higher CAGR but concentrated in 2021 (DD up to -70%); kept binary signals.
- Month-end / quarter-end / options-expiry: no unconditional drift edge found in the day-of-month table; not pursued (no flow visible in candles).

## What worked
Evening-to-Asian-night continuation of large moves in alts. First found as z-scored sign(prev 12h) x next 8-10h from entry hours 17-22 UTC
(net +30-80 bps/trade each year 2020-22 on ADA/DOGE/XRP/SOL, ~0 on BTC/ETH). Refinements, all chosen on 2020-22:
Mon-Fri only (story: US-equity flow), absolute-size filter (4% scaled) in addition to the 1-sigma filter (edge was more stable across years in
absolute bp terms than in z terms), 8 staggered entries 15-22 (placebo shows the whole window works), hold 10h (6h too short for cost, 12-16h decays).
Self-pause: costs ~nothing on dev (only trips if a full year is negative).

## Things to know
- Hourly signals on `bars.resample("1h")` mapped through `to_5m` (visible after the hour closes). Valid-bar guard: an hour counts only if >=11 of 12 5m bars are real.
- First look at BTC/ETH-only and 6-coin versions: BTC/ETH net ~0 (alt1 is the diversified hedge).
- Scripts t*.py / explore*.py are scratch; `final_checks.py` reproduces the robustness table.

## Round 2 (organizer's targets: tail dependence, decay/cost)
- Stops at 0.5/0.75/1/1.5/2 x (30d vol x sqrt(10h)): Calmar 3.11 -> 1.15/1.59/2.14/2.65/2.73. Trailing exits 0.5/1.0/1.5: 1.80/2.12/3.02. Exits do not help; the signal is a noisy drift, not a clean breakout.
- Sizing: binary 3.11 (2x 1.72); cap |move|/A at 1.5/2/2.5: 3.2/3.15/3.05 (2x ~1.8-1.9, worse ex-squeeze); size=min(z,c) c=1.5/2/2.5/3: 3.32/3.41/3.39/3.36 (2x 1.95/2.31/2.34/2.27); z^2 gives
  Calmar 4.1 but DD -46% and 92% of return from 10 days (rejected); inverse sizing 2.0-2.5 with weak returns. Chosen: min(z,2).
- Tail dependence: top-10-days share is ~80-85% for every variant (structure of a continuation book); only ex-squeeze Calmar improved (1.43 -> 1.69 on 2020-23). I could not reduce it without removing the edge.
- Extra sleeves tested with the same engine (50-100% weight alongside night): entries 1-3, 3-6, 6-8, 9-11, 11-13, 12-14 UTC (momentum), BTC/ETH-only z>1.5-2, midnight reversal. All lowered Calmar.
- Hours of the day with entries >= 22 UTC or <= 14 UTC carry no stable continuation (placebo shifts earlier).
