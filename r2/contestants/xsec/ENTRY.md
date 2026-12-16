# XSEC entries: momentum + funding-carry rank books (round 2)

## Idea
Every 8h (closes 00/08/16 UTC) each listed coin gets one score:
`z_xs(vol-scaled log return over 7, 14 and 30 days) + z_xs(-mean funding rate over the last 7 days)`.
`z_xs` is a z-score across the coins at that moment. **Primary:** long the top 2 coins and short the bottom 2,
equal weight, gross 1 before sizing. The book held is the average of the last three 8h decisions, so it works
as three staggered daily books and the fill time matters little. Squeeze guard: a short is dropped once its
coin trades >30% above its 24h low, until the book next changes. REBALANCE = "8h".

| file | NAME | one line |
|---|---|---|
| strategy_primary.py | xsec-momcarry | market-neutral, top-2 long / bottom-2 short on momentum + carry |
| strategy_alt1.py | xsec-momcarry-trendtilt | primary + a deliberate 0.3x trend tilt (each coin, sign of its 7+14+30d return) |
| strategy_alt2.py | xsec-momcarry-halves | same score, top-3 long / bottom-3 short (split at the median) |

## Who pays and why it should continue
- **Momentum (2-4 weeks, relative):** among six coins, narratives and flows rotate slowly (a SOL/DOGE/XRP leg
  runs for weeks). Late money chases them. Classic cross-sectional momentum; in crypto it is strongest at 1-4 weeks.
- **Carry (funding):** coins whose longs pay high funding are crowded with leveraged longs; we short them
  and get paid funding. Over dev the book *received* funding (official size: +$35k). The two legs work against
  each other: high funding usually follows a rally, which momentum likes, so the score asks for "strong but not crowded".
  The return correlation is about -0.27, and each covers the other's bad years (momentum alone lost in 2023; carry alone lost in 2020, 2022 and 2025).
- The book is market-neutral: daily beta to BTC 0.02, correlation 0.07, mean net exposure 0.3%. So it is not
  long beta and should add something different to a fund of trend books.

## Dev scorecard (validate_entry, official size = 20% dev drawdown)
| | primary | alt1 (tilt) | alt2 (halves) |
|---|---|---|---|
| official scale | 0.497 | 0.449 | 0.647 |
| CAGR / maxDD / Calmar 2020->H | +34.1% / -20.0% / 1.71 | +46.3% / -20.0% / 2.31 | +35.3% / -20.0% / 1.76 |
| Sharpe | 1.62 | 1.90 | 1.63 |
| 2x cost Calmar | 1.15 | 1.84 | 1.22 |
| fills 5 min late Calmar | 1.64 | 2.23 | 1.72 |
| from 2022 / 2023 / 2024 / 2025 Calmar | 1.06 / 1.74 / **3.91** / 2.65 | 1.34 / 2.21 / **3.35** / 2.49 | 1.33 / 2.66 / **5.00** / 2.39 |
| 2024->H CAGR / DD | +26% / -7% | +29% / -9% | +41% / -8% |
| per year 2020..2025 | +30 +129 +5 +17 +35 +17 % | +50 +197 +7 +22 +41 +17 % | +13 +130 +4 +14 +65 +19 % |
| trades/week | 4.5 | 4.9 | 4.4 |

All three PASS the validator (look-ahead with bars, funding and outside data changed, determinism). Every year from 2020 to 2025 is positive.
Daily return correlation between my entries is 0.80-0.90, so in practice they are one sleeve.

## Robustness
- **Parameter plateau (engine, official sizing):** carry weight 0.5/0.75/1/1.5 -> Calmar 1.70/1.61/1.71/1.18;
  carry window 72/168/336h -> 1.46/1.71/1.32; lookback sets (168,336) 1.53, (336,720) 1.32, (120,240,480) 1.40,
  (168,336,720,1440) 1.41; K=3 1.76; no squeeze guard 1.56. Recent (2024->H) Calmar is 1.6-5.0 across all of them.
- **Split-sample:** grid of 216 configs (9 lookback sets x 3 carry windows x 4 carry weights x K 2/3), quick
  simulator, daily rebalance at 10 bps. Out-of-sample 2023-2025 Sharpe was positive for 100% of the configs,
  >1 for 84%, median 1.4. The config picked on 2020-22 alone (same lookbacks, carry weight 0.5) did 1.64 out of sample. Configs that use carry have a
  median OOS Sharpe of 1.48; momentum alone has 0.98.
- Decision phase: shifting the daily decision hour (0..20 UTC) keeps Sharpe 1.37-1.70. The tranches average the phase out.
- PnL is spread across coins and years (no single coin carries it; DOGE is a net loser in 2022, 2023 and 2025).

## Risks
- 2021 makes up a big share of the dev compounding. Since 2022 the primary has done +5/+17/+35/+17% a year at official size:
  a realistic holdout is about +15-25%, below the owner's 30% target. alt1/alt2 are the higher-return versions.
- High turnover: fees at official size were about $124k over 6 years. 2x cost cuts Calmar from 1.71 to 1.15.
- Six coins is a thin cross-section. One coin squeezing on the short leg (e.g. a DOGE-style pump) is the main
  tail risk. The 30% guard limits it, but gaps or slow multi-day squeezes get through.
- Worst dev drawdown (Jan 2021) came from giving back a DOGE-long windfall, not from a loss on the core.
- The parameters were chosen with all of dev in view. The plateau is wide, but expect less than the dev numbers.
