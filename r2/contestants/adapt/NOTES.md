# ADAPT: research notes (what I tried, failures included)

All research scripts are in `research/`. Fast screening ran on a daily proxy simulator (`lib.py`: close-to-close daily returns, 10 bps on weight changes, funding approximated as 3 x the last rate). Every number a decision rests on was then re-run in the real engine (`ev.py`, `grid.py`, `roll.py`, `coins.py`) at the official 20% dev-drawdown size.

## 1. Plain rules (proxy, 2020→H, scaled to 20% DD)
- Daily TSMOM per coin, vol-targeted. Long/short Calmar 0.1-0.45 for lookbacks 10-160. Long-only 0.5-0.94. 2025 was negative for most.
- MA-vote ensemble (10..160) long-only: 0.92, recent 1.68, 2025 -2%. Short-only: negative.
- Equal-weight buy and hold: 0.72.
- Conclusion: the plain trend rules are weak, and they are mostly long beta.

## 2. Feature screen (pooled rank IC with the next-day / 5-day return, per year)
Consistent signs: 1-day reversal (IC -0.06, but it faded to about 0 in 2024-25), Coinbase premium (+0.03), funding (-), MVRV (-), VIX level (+ at 5 days). Hour-of-day and weekday seasonality was noisy and cannot pay 10 bps per fill twice a day. I dropped it.

## 3. Walk-forward ML (quarterly refit, expanding window, pooled coins)
- LightGBM on all 25 features, next-day target: IC 0.01/0.07/0.06/0.08/-0.01 for 2021..2025. Long-only proxy Calmar 1.29. Long/short is worse (0.92): ML shorts lose money.
- Ridge on the same features was poor (0.36-0.73). Target horizons of 3 and 7 days were worse than 1 day for LightGBM.
- Hyperparameter plateau (leaves 4/8/16, trees 100/200/400, monthly/quarterly refit) stays within about ±15%. Yearly refits are clearly worse.
- Feature groups: removing the outside data destroys 2021-23 but is much better in 2024-25. Removing funding changes little. This is why there are two models, all-inputs and candles-only. Engine: either one alone with trend gives about 1.3, the two together 2.3.

## 4. Ensembles and adaptive layers (engine numbers unless stated)
- v1, long-only trend + ML-ALL 50/50: Calmar 1.81, recent 1.59, 2025 -4%. It passed the validator.
- Book-level vol targeting (30d): v2 1.56/1.91 with every year positive; the proxy said the same. Kept in the primary for the 1-year left tail (rolling 1-year 10th-percentile Calmar 0.70 vs 0.07 without). The no-PVT version is alt1.
- Smoothing the ML scores with a 3-day EMA cut turnover by about 30% and raised the 2x-cost Calmar (v5 1.71/1.97).
- Two ML models + long-only trend (v6): 1.54/2.16.
- Trend shorts: shorts gated by a BTC < MA regime, BEAR_MA 50-300, gave 1.94-2.06 at a half short share and 2.46/2.35 at a full one. Ungated (symmetric trend) gave 2.31/2.49. The regime switch did NOT beat the plain symmetric rule, so I dropped the gate. The shorts earn little P&L themselves (+$49k of $858k); their value is hedging the long-only ML book.
- Meta-weighting the sleeves by trailing 182/365/730-day Sharpe (quarterly): no better than equal budgets in the proxy (1.12-1.28 vs 1.21). This adaptive layer was rejected.
- Equal budgets with a third ML model (candles + funding) gave 1.93/2.63. Rejected for the lower full-period Calmar and the 81 s runtime under load of the three-model build.

## 5. Final checks
- Refit phase (Feb/Mar quarter starts, monthly): 2.11-2.51. Per-coin P&L is spread over all six coins. Correlation of daily returns with BTC is 0.37 (primary) and 0.46 (alt1). Primary vs alt1: 0.89.
- Both entries PASS `validate_entry.py`. Scorecards: `strategy_primary.scorecard.json`, `strategy_alt1.scorecard.json`.

## Honest caveats
- I chose the architecture after seeing walk-forward results over the whole dev period, so there is selection bias. The plateau around the chosen parameters is wide, but the choice of the sleeve SET was data-driven.
- The book is long-tilted. Its worst case is a slow bear market with low volatility.
