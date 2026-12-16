# NOTES: what I tried (XSEC, round 2)

Research scripts are in `research/`. Fast screens used an hourly vectorized simulator (`research/lib.py`:
weights at an hour close times the next hour's return, 10 bps on weight changes, funding/8 per hour). Finalists
were re-run in the official engine.

## Screens (gross-1 books, daily rebalance, 2020->H)
- **Short-term reversal (1-30 days), rank top/bottom:** strongly negative after costs at every lookback. Dead.
- **Cross-sectional momentum, rank k=2:** a 14-30 day lookback works (Sharpe 1.1-1.2). 1-3 days is negative,
  60-90 days is weak. The lookback curve is bumpy (7d 0.56, 14d 1.13, 30d 1.19, 60d 0.67), so I use a blend of 7/14/30d,
  each scaled by 30-day vol.
- Weekly instead of daily rebalance: about the same or better for a single lookback, but it depends on the phase. Seven-tranche weekly
  averaging did *not* help (Sharpe 0.88). Final: three staggered daily tranches on an 8h clock.
- **Carry (short high funding, long low funding):** a 7-day mean of funding works best (Sharpe 0.85). The 1h-72h means
  are noise or negative. Funding z-scored against its own history: weak. Carry alone has bad years (2020, 2022, 2025).
- **Low volatility, low beta, volume surge, funding change:** alone none of them is useful. As extra score terms
  low-beta added a little in 2021 and nothing recently, volume surge added in 2024 only, and reversal and fund-change hurt. Not used.
- **Alt-vs-BTC relative trend** (each alt against BTC, the alt basket against BTC, all-pairs time-series momentum): worked in 2020-22 and has been
  flat to negative since 2023. Not used.
- **Combination:** momentum and carry books correlate at -0.27. One combined score (z-mom + z-carry) with a rank
  top-2/bottom-2 book: Sharpe 1.51, Calmar 1.69, every year positive. This is the primary.
- Dispersion scaling (bigger book when the cross-section is dispersed): worse. Vol-targeting the book: smoother
  recent numbers, lower full-period Calmar. Not used.
- Rank-linear weights over all six coins: weaker than K=2 or K=3 (Calmar 1.48).

## Engine findings
- REBALANCE=None is wrong for a rank book: unchanged weights hold contracts, and a winning leg (DOGE 2021)
  grows into a huge exposure. The official scale fell to 0.18 (Calmar 0.75). With "8h": scale 0.48, Calmar 1.56.
  "1D" and "4h" give about the same results.
- Squeeze guard on shorts (drop the short once >X above its 24h low until the next book change): X=0.2/0.3/0.5 gives
  Calmar 1.71/1.71/1.53 against 1.56 without it, so it helps a little and consistently. Kept at 0.3.
- A crash guard on longs (the same rule, mirrored) is badly negative (Calmar 0.46): it sells capitulation lows. Dropped.
- Trend tilt (alt1): a 0.3x per-coin sign-of-momentum overlay. Correlation of the trend book to the XS book is about 0.2.
  Calmar rises 1.71 -> 2.31 and the 2x-cost Calmar 1.15 -> 1.84. Recent Calmar falls a little (3.91 -> 3.35).
  It is an alternate because part of its gain is 2021 beta.

## Failures / caveats
- My entries are 0.8-0.9 correlated with each other. They are one idea in three sizes, not three ideas.
- Turnover is high. Fees are about a third of the gross edge at official size.
