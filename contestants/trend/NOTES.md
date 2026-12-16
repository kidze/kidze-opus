# NOTES - what was tried (lab on 2020-2022; 2023 looked at only for frozen candidates)

Tools: `lab.py` (daily approximate evaluator `fast`, signals), `trendlib.py` (final code), t*.py experiment scripts, `b4h.py` (4h evaluation check).

1. Single-lookback sign momentum, tv-scaled inverse-vol: Calmar jumps 0.3-2.9 between neighbouring lookbacks (20 vs 30 days!) - pure noise; blends needed. Blends of 4-6 lookbacks: Calmar ~1.0-1.4 symmetric.
2. Signal families on daily bars (EMA crossover, Donchian position, return t-stat, sign): all Sharpe 1.1-1.7 at short scale 0.5, all trade the same few trends; ensemble A (14 signals) Calmar ~1.9 (2020-22).
3. Short side: short-only earns ~0 in dev; symmetric worse than long-biased; 2022 the only year shorts helped. Kept 0.5 as a compromise (plateau 0.25-0.75).
4. Rejected: portfolio-level vol targeting (cuts size in trends: Calmar 1.8->1.3-1.6), BTC-200d regime filters (1.4-1.5 vs 1.8; 100d same as base), BTC-trend mix into altcoin signals (+0.2, within noise, dropped), no-vol-scaling and vol exponents (equal within noise), sub-daily signal speeds (same Sharpe, no gain), signal-strength deadbands.
5. Breakout + ATR trailing stop (B): tighter stops (2-3 ATR) beat wide (4-6) on dev; accepted as an ensemble over 1.5-3.5 and N 10-160 rather than the single best cell. B > A in both 2020-22 (2.5 vs 1.9) and 2023.
6. A fast-evaluator bug found and fixed: funding was aggregated on UTC days when testing shifted day grids (phase tests were off until fixed).
7. Not done: intraday (1h) trend systems, ML, cross-sectional momentum (other contestants), anything using funding as a signal.

## Round 2 (organizer asked for chop/underwater improvements; all rejected, files unchanged)
Criterion: must beat primary in 2020, 2021 and 2022 and on the plateau. None did.
* Gates on the primary (all on 2020-22, size re-fit to 20% DD): market efficiency-ratio gate (Calmar 2.6 -> 1.6-2.0), vol-ratio gates (+/- direction both inconsistent: 3.0 or 1.8), breadth gate (2.3), strategy-equity meta-trend (30d 2.0, 60d 3.3, 120d 2.6: a single lucky cell, not a plateau).
* Multi-timeframe confirmation (fast breakouts only when slow agrees; price vs MA50/MA100): 2.2-2.9, noise around the base 2.6; MA100 filter worse.
* Pyramiding into winners: 2.4-2.6 (no gain).
* Slower channels (adding 320d, wide stops): 2.3-2.75; slower systems help 2022 (+3..+9%) but cost 2020 (+7..24% vs +85%): a trade-off, not an improvement.
* Faster 4h channels (1-32 day): Sharpe 0.9-1.5, 21H2-22 Sharpe -0.3..-0.7: worse in chop, not a diversifier.
* Sleeves: daily time-series and Bollinger mean-reversion lose in dev (Sharpe -1); short-horizon momentum flips sign by year; cross-sectional momentum (L10 top-2 long/short) is erratic across L (Calmar 2.4 at L10, 0.6 at L20, 2023 -27%); relative trend alt/BTC Calmar 0.68. Mixing 15-30% of rel-trend or xs-mom into the primary: 20-22 Calmar 2.3-2.55 vs 2.50, full-dev 1.2-1.55 vs 1.52.
* More symmetric book via confirmed-bear shorts (coin or BTC slow trend negative, short size 0.5/1.0): 1.5-2.3 vs 2.6.
Conclusion: the chop bleed (long-side false breakouts, win rate ~20%) is the price of the convex payoff; no price-only gate tested separates it robustly. alt2 stays as the symmetric hedge.
