# ROUND 2 PICKS (frozen on dev data; the holdout is opened only after this file is pushed)

Frozen 2026-12-17 05:37:36 local. Rule: r2/SPEC.md 'Organizer's fund rule'. Official size = dev max drawdown 20%. Dev = 2020-01-01 -> 2025-12-16; recent = 2024-01-01 -> 2025-12-16.

| entry | name | dev CAGR | dev maxDD | dev Calmar | recent Calmar | forward score | 2x-cost Calmar | 5m-late Calmar | trades/wk | yrs up | passes rule |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xsec__strategy_alt2 | xsec-momcarry-halves | +35.3% | -20.0% | 1.76 | 5.00 | 3.38 | 1.22 | 1.72 | 4.4 | 6/6 | yes |
| macro__strategy_primary | macro-riskon-trend | +63.3% | -20.0% | 3.16 | 3.30 | 3.23 | 2.86 | 3.13 | 1.4 | 5/6 | yes |
| trend__strategy_primary | trend-mpe-fund | +68.6% | -20.0% | 3.43 | 2.95 | 3.19 | 2.42 | 3.16 | 7.7 | 6/6 | yes |
| trend__strategy_alt1 | trend-mpe-sym | +64.5% | -20.0% | 3.22 | 2.68 | 2.95 | 2.12 | 2.93 | 7.7 | 6/6 | yes |
| xsec__strategy_alt1 | xsec-momcarry-trendtilt | +46.3% | -20.0% | 2.31 | 3.35 | 2.83 | 1.84 | 2.23 | 4.9 | 6/6 | yes |
| xsec__strategy_primary | xsec-momcarry | +34.1% | -20.0% | 1.71 | 3.91 | 2.81 | 1.15 | 1.64 | 4.5 | 6/6 | yes |
| adapt__strategy_alt1 | adapt-trend-ml-ensemble-novt | +51.6% | -20.0% | 2.58 | 2.57 | 2.58 | 2.00 | 2.49 | 4.3 | 5/6 | yes |
| carry__strategy_alt1 | xs-mom-carry-trend | +45.5% | -20.0% | 2.27 | 2.61 | 2.44 | 1.96 | 2.14 | 2.2 | 6/6 | yes |
| adapt__strategy_primary | adapt-trend-ml-ensemble | +46.1% | -20.0% | 2.31 | 2.49 | 2.40 | 1.75 | 2.20 | 4.4 | 6/6 | yes |
| carry__strategy_primary | xs-mom-carry | +36.8% | -20.0% | 1.84 | 2.92 | 2.38 | 1.60 | 1.78 | 2.0 | 6/6 | yes |
| macro__strategy_alt2 | macro-riskon-majors | +42.3% | -20.0% | 2.11 | 2.42 | 2.27 | 1.93 | 2.04 | 0.4 | 5/6 | yes |
| swing__strategy_primary | cb-premium-flow | +44.7% | -20.0% | 2.23 | 2.28 | 2.26 | 1.33 | 2.23 | 17.8 | 6/6 | yes |
| carry__strategy_alt2 | xs-mom-carry-voltarget | +38.9% | -20.0% | 1.94 | 2.28 | 2.11 | 1.57 | 1.92 | 2.1 | 6/6 | yes |
| swing__strategy_alt1 | cb-premium-flow-majors | +47.9% | -20.0% | 2.39 | 1.69 | 2.04 | 1.23 | 2.20 | 6.2 | 6/6 | yes |
| macro__strategy_alt1 | macro-riskon-trend-novt | +50.4% | -20.0% | 2.52 | 1.42 | 1.97 | 2.39 | 2.42 | 1.4 | 4/6 | yes |
| swing__strategy_alt2 | cb-premium-flow-patient | +29.4% | -20.0% | 1.47 | 2.23 | 1.85 | 1.14 | 1.41 | 7.7 | 6/6 | yes |

## Organizer's fund (pre-registered rule, r2/SPEC.md)

Members (equal budgets 0.167, k = 1.5491): xsec__strategy_alt2, macro__strategy_primary, trend__strategy_alt1, carry__strategy_alt1, adapt__strategy_primary, swing__strategy_primary

Dev: CAGR +87.9%, max DD -20.0%, Calmar 4.39, Sharpe 2.52; at 2x cost Calmar 3.21.

Per year (dev): 2020 +118.7%, 2021 +190.9%, 2022 +20.4%, 2023 +85.6%, 2024 +145.0%, 2025 +22.8%

Every .py file in each entry's folder is hashed in picks.json; run_holdout.py refuses changed files.
