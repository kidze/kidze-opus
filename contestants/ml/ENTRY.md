# ML contestant: entries (all validated PASS on dev)

| file | name | idea | dev official (20% DD size) CAGR / maxDD / Calmar / trades per week | at 2x cost | 5 min late |
|---|---|---|---|---|---|
| strategy_primary.py | ml-blend | 50% monotone walk-forward LightGBM score + 50% parameter-free feature composite | +39.0% / -20.0% / 1.95 / 2.5 | Calmar 1.29 (DD -25.8%) | 1.92 |
| strategy_alt1.py | ml-zcomp | the non-ML baseline: equal-weight z-score composite of the same 10 features, no fitting | +38.5% / -20.0% / 1.92 / 3.0 | 1.44 (DD -22.9%) | 1.95 |
| strategy_alt2.py | ml-trend-mono | pure ML: pooled monotone LightGBM, 3 horizons, quarterly walk-forward refits | +27.4% / -20.0% / 1.37 / 2.2 | 0.95 (DD -24.4%) | 1.37 |

Exact numbers are in the three `*.scorecard.json` files (written by `validate_entry.py`).

## Idea
Ten features per coin on 4h candles: returns over 3d / 7d / 14d / 30d, distance to the 7d and 30d average in vol units,
drawdown from the 30d high, position inside the 7d range, 3d/30d volatility ratio (vol expansion), 30d volume z-score.
Score high = trending up with expanding volatility and volume. Position = max(0, score) x inverse daily vol per coin,
decided once a day (04:00 UTC close), long or flat, never short. About 64% of the time in the market, mean gross about 0.2 of
the official size unit, max gross 1.4x as submitted.

ML part: one pooled LightGBM (6 leaves, 150 trees, lr 0.03, min 400 rows/leaf, strong L2) for each of three targets
(forward 3d / 7d / 14d return divided by trailing vol), ALL features constrained monotone increasing. Refit on fixed calendar
dates every quarter from 2020-04-01, expanding window, rows whose target is not closed by the refit date are dropped (purge
= horizon), predictions used only for bars after the refit. Fixed prediction scale constants (no look at the future std).

## Why it should last
Time-series momentum and volatility/volume expansion breakouts in a small, retail-dominated, trend-prone market; flat in
downtrends (no short leg: shorts lost in every dev year, see NOTES). Who is on the other side: late sellers into
breakouts and dip-buyers fading trends. Honest caveat: the dev window 2020-2023 contains two bull legs.

## Parameters (nothing was tuned finely)
horizons 18/42/84 bars of 4h; 10 features; leaves 6; trees 150; refit quarterly; daily decision; weight step 0.01; cap 1.0 per coin.

## Robustness evidence (dev, official size)
- ML hyperparameters (trees 80-300, leaves 3-12, min leaf 400-1000, colsample, seeds 0-3): Calmar 1.29-1.55 for the pure ML (earlier version), no cliff.
- composite: drop any one of the 10 features: Calmar 1.58-2.12; trend-only 8 features 1.59; update hold 3h-12h bars: 2.0-2.2.
- leave one coin out (retrain and re-trade): blend 1.54-2.25, composite 1.55-2.15. Every coin alone is positive (Calmar 0.5-1.8).
- Sub-periods (composite): 2020-01..2021-06 Calmar 6.2, 2021-07..2022-12 Calmar 0.36 (flat, +7% CAGR), 2023 Calmar 2.1. 2022: -5% to -6%.
- 2x cost: Calmar 1.3-1.4 (blend, composite). Fills 5 min late: no change.
- Look-ahead check (cut / random / x3 / div3 futures) passes on all three; deterministic; one run 0.5 s (composite) to 7 s (ML).

## Risks and honest concerns
1. ML does NOT earn its complexity on dev: the fitted LightGBM (Calmar ~1.4) is worse than the unfitted equal-weight
   composite of the same features (1.9), and any single feature (ret180, Calmar 1.3) is nearly as good as ML. The blend
   is a hedge against the composite's fixed weights, not a gain.
2. The feature list was chosen with dev in view (2023 was looked at repeatedly). The dev Calmar is optimistic.
3. Long-only: in a persistent bear/chop regime it only sits in cash and bleeds whipsaw costs (2022: -6%).
4. 2021 contributes +90% of one year; the result leans on alt rallies (SOL, DOGE).
5. Funding drag on longs is about 10%/yr of equity in dev bull years.
