# ADAPT: entries

| file | NAME | one line |
|---|---|---|
| `strategy_primary.py` | adapt-trend-ml-ensemble | Daily, equal budgets: symmetric MA-trend vote (long/short) + two walk-forward LightGBM models (all inputs / candles only, long-only), per-coin vol targeting, then book-level vol targeting (1%/day on its own 30-day P&L vol) |
| `strategy_alt1.py` | adapt-trend-ml-ensemble-novt | The same book without the book-level vol targeting (PVT = False) |

## Idea
Three weak, different sleeves, each sized per coin to a volatility budget, summed with equal budgets:
1. **TREND**: per coin, average of sign(close / MA(L) - 1) for L = 10, 20, 40, 80, 160 days; long and short. Alone it is weak (Calmar 0.31), but it is the book's hedge: it goes short when coins trend down, while the ML sleeves are long-only.
2. **ML-ALL**: one LightGBM model pooled over the six coins. It predicts the next day's return divided by volatility from 25 features: returns over 1 to 60 days, vol, funding level/7d/cross-section, Fear & Greed level and 7d change, VIX level/5d change, S&P 20d, stablecoin 30d growth, BTC MVRV, Coinbase premium (cb_btc vs the Binance perp) and its 7d mean, dollar 20d, BTC 7/30d, cross-sectional 7/30d, drawdown from the 60d high. Long-only: weight = clip(score, 0, 2) x 2% daily vol / coin vol.
3. **ML-CANDLES**: the same model with the funding and outside-data features removed.

**Walk-forward:** a refit on the 1st of every calendar quarter (first 2021-01-01). Each refit trains on an expanding window, using only rows whose label (the next day's close) was already known at the refit. Scores are normalised by their own trailing 365-day mean size and smoothed with a 3-day EMA. Before the first fit, the ML budgets go to the trend sleeve.
**Adaptive sizing:** the summed book is scaled by 1% / (30-day realised vol of the book's own past daily P&L), capped at 2x. Weights sit on a 1/120 grid. Decisions once a day at 00:00 UTC; REBALANCE = None.

## Why it should keep working
- **Who pays.** Trend: slow information diffusion and herding in a retail-heavy market. ML: next-day predictability that leveraged perp traders pay for when they chase moves and crowd into one side. In the features this shows up as short-term reversal, funding crowding, the Coinbase (US spot) premium leading the perp, and fear/VIX spikes paying a risk premium. Vol targeting: volatility clusters, so cutting size when vol jumps avoids most of a crash.
- **The ensemble earns its place out of sample.** Each sleeve alone is mediocre; together they reach Calmar 2.31. Ablations at official size (Calmar / recent 2024→H):

| book | Calmar | recent |
|---|---|---|
| trend L/S alone | 0.31 | 0.29 |
| trend + ML-ALL | 1.25 | 0.95 |
| trend + ML-CANDLES | 1.33 | 1.39 |
| all three | 2.31 | 2.49 |

  The two ML models work in different years: ML-ALL in 2021-23, ML-CANDLES in 2024-25. Their mix is far better than either one.
- **Edge spread across coins.** Dev P&L at official size: ADA 107k, BTC 116k, DOGE 167k, ETH 166k, SOL 143k, XRP 158k. Correlation of daily returns with BTC is 0.37. The book is not only long beta: average net exposure is +0.18 at a gross of 0.31.

## Dev scorecard (validator, official size, 2020-01-01 → H)
| | primary | alt1 |
|---|---|---|
| official scale | 1.006 | 1.143 |
| CAGR / maxDD / Calmar | +46.1% / -20.0% / 2.31 | +51.6% / -20.0% / 2.58 |
| 2x cost Calmar | 1.75 | 2.00 |
| fills 5 min late Calmar | 2.20 | 2.49 |
| trades/week | 4.4 | 4.3 |
| per year 2020..2025 | +35 +129 +10 +43 +51 +31 % | +50 +165 -1 +46 +86 +12 % |
| from 2022 / 2023 / 2024 / 2025 → H, Calmar | 1.65 / 2.10 / 2.49 / 2.05 | 1.62 / 2.30 / 2.57 / 0.73 |
| rolling 1-year windows (monthly starts 2020-01..2024-12): median Calmar / 10th pct / share of windows positive | 2.94 / 0.70 / 97% | 3.69 / 0.07 / 90% |

The primary is the one I would hold: every year is positive and the 1-year left tail is much better, which is what a single 12-month holdout scores. Alt1 has the higher dev Calmar but a weaker 2025. The two correlate 0.89.

## Robustness (engine, official size; Calmar / recent)
- Refit schedule phase: Jan/Apr/Jul/Oct 2.31/2.49; Feb/May/Aug/Nov 2.11/2.34; Mar/Jun/Sep/Dec 2.40/2.31; monthly 2.51/2.54.
- Trend vol target 0.3 / 0.5 / 0.8: 2.22 / 2.31 / 1.71. Lookbacks (20,40,80) 1.96/2.26; (5..80) 2.17/2.96; (10..320) 2.20/2.57. ML vol target 3%: 2.16/2.49.
- ML smoothing span 1 / 3 / 5: 2.09 / 2.31 / 2.12. Book vol window 60 days: 2.07/2.34. Adding a third model (candles + funding): 1.93/2.63.
- LightGBM leaves 4/8/16 and trees 100/200/400, on the proxy simulator: all within about ±15%.
- The validator's look-ahead check passes: bars, funding and outside data are cut, randomised, x3 and ÷3 after 6 cuts. Determinism passes. make_weights runs in about 6-30 s depending on machine load.

## Risks
- Long tilt. In a slow, low-volatility bear market both ML sleeves sit long while the trend hedge is small, and the drawdown could exceed the dev level.
- The ML-ALL edge from the outside data faded in 2024-25. The ensemble leans on ML-CANDLES for the recent years.
- The architecture was chosen on the full dev window: two ML models, a symmetric trend, book vol targeting. The fits are walk-forward, but the design choices carry some selection bias, so expect a lower holdout Calmar than dev.
- Costs matter: 2x cost takes the Calmar from 2.31 to 1.75. Funding paid on dev was about $74k.
- 2021 (+129%) flatters the full-period number. Judge it on the later starts instead (2.49 from 2024, 2.05 from 2025).
