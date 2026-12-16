# CROSS notes: what was tried

Method: explored 2020-2022 with an hourly vectorised simulator (lab.py, no funding), confirmed in the real engine; looked at 2023 only for the finalists. All code in this folder (t*.py are the experiments).

## Rejected
- Short-horizon (1-72h) cross-sectional momentum/reversal on rank weights: reversal negative at all horizons; momentum gross ~10 bps per unit of turnover at 48-72h, i.e. break-even after 10 bps fees. Net Sharpe < 1 at 24h updates.
- Lead-lag BTC -> alts at 5m/15m/1h/4h: correlation between BTC past return and alt future return is NEGATIVE (-0.03 to -0.08), too small versus costs. Dead.
- Cross-sectional factor zoo (idio vol, MAX, skew, range, Amihud, dollar-volume, long-term reversal, volume surge, volume-conditioned reversal): either sign flips by year (size/liquidity: -0.6/+4.5/-1/+2.1, just an alt-vs-BTC beta bet) or net edge < costs. Not used.
- Pure cross-sectional momentum (rank/z on raw or residual 7-30d returns): net Sharpe ~1.2 in dev, but dev Calmar only ~0.4-1.2 at official size (2021 flat/negative). Kept only as 30% of alt2.
- Vol-managing the book (target its own trailing vol): looked good with a fixed reference (+50% Calmar) but this was leverage-in-calm leakage; with a causal trailing-median reference the gain vanished. Dropped.
- Regime gates: trailing-performance gate of the book (30-180d) hurt; correlation-regime scaling (1-avg corr) hurt Calmar although terciles looked informative (the tercile split was in-sample noise).
- Inverse-vol weighting, soft (tanh) signal, no-BTC-hedge variant (Sharpe 1.3 vs 2.2), fast ratio trend (lookbacks 3-10d: Calmar 1.2, cost-fragile), blends with fast ratio.

## Findings worth keeping
- Forced daily re-size (REBALANCE="1D") matters for a hedged book: exposures drift with price; it lifted dev Calmar and costs little.
- Hysteresis (0.25 sigma) cuts turnover ~30% with the same edge.
- Calmar noise across update phases is +-0.4, so phase-averaged books are used.

## Round 2 (organizer asked for a bear/chop component)
Looked for something that earns in 2022-23 without year-tuned parameters. Nothing robust found:
- Partial / no BTC hedge (hedge fraction 0..0.75): much worse dev Calmar (1.0-2.0 vs 2.9).
- Vol brake on the book (de-risk when trailing book vol is high; 360-1440h windows, 3 thresholds): scale rises 0.62 -> 0.8 but 2022/2023 returns do not improve; dev Calmar equal or lower. (An earlier sim that looked +50% was window-erratic noise.)
- Reversal at extremes (|resid z|>1.5-3.5, 3-30d): negative in 2020-22 at every setting.
- Weekday / hour-of-day alt-vs-BTC seasonality: pattern does not repeat between years (corr ~0).
- Tail-shape factors (skew etc.): sign flips with the window (120-240h negative, 336-1440h positive); fragile, rejected.
- Donchian breakout on the residual ratio: same information as the sign ensemble (corr 0.92).
- Rotating lookbacks by trailing performance: marginal and noisy.
- Blends with cross-sectional momentum (raw / residual): 2022 Sharpe up (0.9 -> 1.4), 2023 up (0.2 -> 0.6) in the hourly sim, but dev Calmar falls (2.9 -> 2.0-2.6) and in the engine at official size 2022-23 stay ~+20% / ~0%.
2023 attribution: the ratio trend was short alts (long BTC leg) into the 2023 alt rebound; alt legs lost ~-27% at official size, BTC leg gained +25%. Pure regime whipsaw, nothing structural.
Primary kept unchanged. The checker was strengthened: all three files re-validated PASS.
