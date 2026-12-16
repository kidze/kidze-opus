# TREND entries (round 2)

| file | NAME | idea |
|---|---|---|
| `strategy_primary.py` | `trend-mpe-fund` | Multi-clock SMA trend ensemble on 6 perps, inverse-vol sized; alt longs only while BTC trends up; shorts at half size and only while 3-day mean funding >= 0.005%/8h |
| `strategy_alt1.py` | `trend-mpe-sym` | Same, shorts at full size (less long beta, more bear insurance; daily corr with primary 0.95) |

Shared code: `trend_core.py` (pure function of the bars; no file reads, no randomness). `REBALANCE = "1D"`.

## Rule
For each clock in {4h, 6h, 8h, 12h} and each coin:
1. score = mean over L in {10, 20, 40} days of sign(close / SMA_L - 1), so it is one of -1, -1/3, +1/3 or +1.
2. Alt longs (ETH SOL XRP ADA DOGE) are zeroed while BTC's own score on that clock is <= 0.
3. Shorts are multiplied by 0.5 (primary) or 1.0 (alt1), and zeroed while the coin's mean settled funding rate over the last 3 days is < 0.00005 (0.005%/8h, half the Binance baseline).
4. weight = score x 2% / (20-day daily vol) / 6. The four clocks are averaged.
The official scale (dev DD 20%) is 1.574 for the primary and 1.322 for alt1. The primary's average gross is about 0.39x (max about 1.8x).

## Why it should keep working
- **Who pays:** slow-moving capital and late chasers. Crypto trends persist for days to weeks because flows (ETF/treasury buying, leverage build-up, liquidation cascades) arrive over time. This is the time-series-momentum premium, and it is documented across asset classes.
- **BTC gate:** alts follow BTC. Alt breakouts against a falling BTC tend to fail, so cutting them removes the worst long trades.
- **Funding gate on shorts:** negative or sub-baseline funding means the shorts are crowded and paying. That is where short squeezes start. Shorting only when funding is normal means shorts usually also collect carry. Losing short trades in the 2023-24 bull fell sharply, and the 2022 bear still paid.
- **Four clocks:** the 1D-only version was much worse than the 12h version (1.07 vs 2.32 Calmar), so bar phase alone moves results a lot. Averaging 4h, 6h, 8h and 12h removes that luck.

## Dev scorecard at official size (validate_entry.py PASS)
| | primary | alt1 |
|---|---|---|
| CAGR / maxDD / Calmar 2020->H | +68.6% / -20.0% / **3.43** | +64.5% / -20.0% / 3.22 |
| Sharpe, PF, win rate | 1.91, 1.75, 23% | 1.86, 1.65, 23% |
| 2x cost Calmar (DD) | 2.42 (-22.2%) | 2.12 (-22.7%) |
| 5 min late Calmar | 3.16 (92% of normal) | 2.93 (91%) |
| from 2022 / 2023 / **2024** / 2025 -> H Calmar | 2.72 / 3.38 / **2.95** / 0.92 | 2.78 / 2.98 / 2.68 / 0.88 |
| per year 2020..2025 | +125 +79 +21 +101 +99 +16 % | +117 +55 +45 +86 +87 +15 % |
| trades/week, avg hold | 7.7, 91 h | 7.7, 91 h |
| worst month, longest under water | -7.5%, 202 days | -10.9%, 172 days |

## Robustness evidence (research/*.log)
- **Leave one coin out:** Calmar 2.47 to 3.09 in an earlier version (no coin carries it). Every coin is profitable in total.
- **Lookbacks:** (8,16,32) 1.90, (10,20,40) 2.34, (12,24,48) 1.74, (15,30,60) 1.45 (pre-funding-gate version, so no knife-edge).
- **Funding gate plateau** (all beat no gate at 2.13):

  | threshold | Calmar | | averaging window | Calmar |
  |---|---|---|---|---|
  | 0 | 2.90 | | 1.5 days | 3.38 |
  | 2.5e-5 | 3.02 | | 3 days | 3.43 |
  | 5e-5 | 3.43 | | 7 days | 3.46 |
  | 1e-4 | 3.33 | | | |

- **Short size** 0.5, 0.75 and 1.0 give 3.43, 3.32 and 3.22.
- **Not just long beta:** daily correlation with BTC is 0.24 (alt1: 0.02). The short book made money in 2022 and 2025, and the strategy was positive in every dev year.

## Risks
- In chop years the edge is thin. 2025 made only +16% (Calmar 0.92). If 2026 is range-bound, expect roughly 0-20%, below the owner's 30% wish.
- Low win rate (23%): whipsaw periods cost money: the longest drawdown lasted about 6.5 months.
- About 98x annual turnover at official size. Fees are the main drag, but at 2x cost the Calmar is still 2.4.
- I picked the funding gate after looking at dev results (one idea plus a plateau check), so some selection bias is in its +1.0 Calmar gain. Expect less on the holdout.
- If Binance changes its funding mechanics (baseline rate or interval), the short gate shifts.
