# PICKS (frozen on dev data; the holdout is opened only after this file is pushed)

Frozen 2026-12-17 02:33:40 local. Rule: SPEC.md 'Organizer's portfolio rule'. Official size = dev max drawdown 20%.

| entry | name | dev CAGR | dev maxDD | dev Calmar | 2x-cost Calmar | 5m-late Calmar | trades/wk | yrs up | passes rule |
|---|---|---|---|---|---|---|---|---|---|
| flow__strategy_primary | flow-shock-trend-DF | +94.1% | -20.0% | 4.70 | 3.61 | 4.11 | 6.8 | 4/4 | yes |
| zoo__strategy_alt1 | zoo-top8-breakout | +88.1% | -20.0% | 4.41 | 3.61 | 3.87 | 3.4 | 4/4 | yes |
| flow__strategy_alt1 | flow-shock-trend-D | +87.4% | -20.0% | 4.37 | 3.93 | 4.20 | 1.8 | 4/4 | yes |
| revert__strategy_primary | revert-flush-bounce | +79.0% | -20.0% | 3.95 | 3.60 | 2.67 | 2.0 | 4/4 | no: late>=70% |
| revert__strategy_alt2 | revert-flush-deep | +73.0% | -20.0% | 3.65 | 3.49 | 2.23 | 0.7 | 4/4 | no: late>=70% |
| flow__strategy_alt2 | flow-shock-trend-F | +66.8% | -20.0% | 3.34 | 2.62 | 2.84 | 8.8 | 4/4 | yes |
| zoo__strategy_alt2 | zoo-ensemble-37-hedged | +58.4% | -20.0% | 2.92 | 2.22 | 2.51 | 3.8 | 4/4 | yes |
| zoo__strategy_primary | zoo-ensemble-37 | +58.2% | -20.0% | 2.91 | 2.42 | 2.59 | 3.6 | 4/4 | yes |
| cross__strategy_primary | cross-ratio-trend | +57.2% | -20.0% | 2.86 | 2.34 | 2.89 | 2.2 | 3/4 | yes |
| breakout__strategy_primary | bo-expansion-blend | +53.4% | -20.0% | 2.67 | 2.04 | 2.49 | 2.4 | 4/4 | yes |
| cross__strategy_alt2 | cross-ratio-plus-xsmom | +51.1% | -20.0% | 2.56 | 2.10 | 2.52 | 2.6 | 3/4 | yes |
| cross__strategy_alt1 | cross-ratio-trend-slow | +50.3% | -20.0% | 2.52 | 2.10 | 2.46 | 1.8 | 3/4 | yes |
| clock__strategy_alt1 | clock-night-binary | +49.6% | -20.0% | 2.48 | 1.25 | 2.43 | 10.0 | 4/4 | yes |
| clock__strategy_primary | clock-night-z | +48.4% | -20.0% | 2.42 | 1.50 | 2.46 | 10.1 | 4/4 | yes |
| revert__strategy_alt1 | revert-flush-fast | +47.2% | -20.0% | 2.36 | 2.03 | 1.50 | 2.8 | 4/4 | no: late>=70% |
| breakout__strategy_alt2 | bo-keltner-expansion | +46.9% | -20.0% | 2.35 | 1.62 | 2.21 | 2.9 | 4/4 | yes |
| breakout__strategy_alt1 | bo-donchian-expansion | +43.2% | -20.0% | 2.16 | 1.82 | 2.01 | 1.6 | 4/4 | yes |
| ml__strategy_primary | ml-blend | +39.0% | -20.0% | 1.95 | 1.29 | 1.92 | 2.5 | 3/4 | yes |
| ml__strategy_alt1 | ml-zcomp | +38.5% | -20.0% | 1.92 | 1.44 | 1.95 | 3.0 | 3/4 | yes |
| clock__strategy_alt2 | clock-night-z-6coins | +32.3% | -20.0% | 1.62 | 0.96 | 1.57 | 14.4 | 4/4 | yes |
| trend__strategy_primary | trend-breakout-atr | +30.4% | -20.0% | 1.52 | 1.38 | 1.53 | 1.0 | 3/4 | yes |
| ml__strategy_alt2 | ml-trend-mono | +27.4% | -20.0% | 1.37 | 0.95 | 1.37 | 2.2 | 3/4 | yes |
| trend__strategy_alt1 | trend-blend-ab | +22.4% | -20.0% | 1.12 | 1.00 | 1.12 | 1.4 | 4/4 | yes |
| trend__strategy_alt2 | trend-breakout-sym | +17.7% | -20.0% | 0.88 | 0.80 | 0.89 | 1.0 | 4/4 | no: calmar>=1 |

## Organizer's fund (pre-registered rule)

Members (equal budgets 0.250, k = 1.4439): flow__strategy_primary, cross__strategy_primary, breakout__strategy_primary, clock__strategy_alt1

Dev: CAGR +106.8%, max DD -20.0%, Calmar 5.34, Sharpe 2.34; at 2x cost Calmar 3.47.

Per year (dev): 2020 +148.1%, 2021 +297.4%, 2022 +37.1%, 2023 +35.3%

Every .py file in each entry's folder is hashed in picks.json; run_holdout.py refuses changed files.
