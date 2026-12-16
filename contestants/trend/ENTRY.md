# TREND entries (contestant "trend")

Files: `strategy_primary.py` (trend-breakout-atr), `strategy_alt1.py` (trend-blend-ab), `strategy_alt2.py` (trend-breakout-sym); shared code `trendlib.py`. All three PASS `validate_entry.py` (scorecards next to the files).

## Idea
Daily time-series trend following on BTC ETH SOL XRP ADA DOGE, same rule on every coin.
* PRIMARY: Donchian breakout (10/20/40/80/160-day channel) with an ATR(20) trailing stop (1.5/2/2.5/3/3.5 ATR), 25 configs averaged into a signal in [-1,1]. Long on an upside breakout until stopped, short (half size) on a downside breakout.
* ALT1: 50/50 blend of the primary signal and 14 smooth signals (EMA crossovers 5/20..40/160, Donchian position, return t-stats, return signs; 5-160d).
* ALT2: primary with full-size shorts (symmetric) - insurance for a bear holdout; lower dev Calmar.
Sizing: weight = signal x 0.6/vol(60d EWMA), split over the coins listed that day (inverse-vol risk parity), shorts x0.5 (primary/alt1). Decisions on completed daily candles; weights averaged over four daily grids phase-shifted by 0/6/12/18h (kills "which UTC hour closes the day" luck). `REBALANCE=None`; weights change daily (small trades).

## Why it should persist
Crypto returns are fat-tailed and positively autocorrelated at 1-8 week horizons (herding, slow information diffusion, leveraged liquidations that extend moves). Trend following is paid for taking the whipsaw cost; the other side is mean-reversion/contrarian flow that gets run over in big trends. Stops cut losers, winners are left to run, so payoff is convex (profit factor ~2.9). Shorts are smaller because dev shows crypto bounces violently and longs earn from the persistent upward drift/adoption beta; this is a bet on the future looking like the past in that respect.

## Dev scorecard (official size = scale for 20% dev max DD; window 2020-2023)
| entry | scale | CAGR | maxDD | Calmar | Sharpe | trades/wk | 2x cost Calmar | 5m late Calmar | per year 20/21/22/23 |
|---|---|---|---|---|---|---|---|---|---|
| primary | 0.736 | +30.4% | -20.0% | 1.52 | 1.63 | 1.0 | 1.38 (CAGR 29.2%, DD -21.2%) | 1.53 | +55/+55/-2/+22 |
| alt1 | 0.737 | +22.4% | -20.0% | 1.12 | 1.48 | 1.4 | 1.00 | 1.12 | +28/+49/0/+17 |
| alt2 | 0.457 | +17.7% | -20.0% | 0.88 | 1.28 | 1.0 | 0.80 | 0.89 | +32/+30/+3/+9 |
On 2020-2022 only (the lab, size for 20% DD there): primary Calmar 2.50, Sharpe 1.75 (2x cost 2.34). 2023 was looked at once per frozen family and never used to choose parameters; the drop to 1.5 on full dev is the 2022-23 chop (underwater Sep 2021 - Oct 2023, then +33% in Oct-Dec 2023).

## Robustness evidence (2020-2022 lab, primary B family, size re-fit to 20% DD each time)
* Plateau, Calmar: channel lengths x0.5/0.7/1.0/1.4/2.0 -> 2.55/2.33/2.23/2.46/2.18 (older 8-config set); stop width x0.6..1.5 -> 2.41/2.54/2.23/2.11/1.92; vol span 20/40/60/90/120 -> 1.99/2.16/2.23/2.31/2.39; ATR length 10/20/40 -> 2.11/2.23/2.24. Single config (N=40,k=2.5) is worse (1.72): the ensemble is what is robust. Stops of 4+ ATR clearly worse (k=4,6 gave Sharpe 0.8-1.4 vs 1.4-1.9 for k=2-3).
* Short scale 0/0.25/0.5/0.75/1.0 -> 1.79/2.31/2.23/2.11/1.76 (long-only and symmetric both worse; 0.5 is a middle value, not the max).
* Phase shift of the daily grid 0/6/12/18h: Calmar 2.57/2.39/2.82/2.41 (fast evaluator, single phase each); averaging all four is used.
* Timeframe: same channel logic evaluated every 24h/12h/4h with daily ATR: Calmar 2.44/2.49/2.56 - no dependence on coarse sampling.
* Every coin alone is profitable 2020-22 (CAGR at the entry's size: BTC +6.7%, ETH +9.9%, SOL +7.0%, XRP +5.0%, ADA +10.8%, DOGE +4.7%); leave-one-out Calmar 2.1-2.9. 2023 per coin: BTC +8.6, ETH +1.9, SOL +15.2, XRP -4.1, ADA +11.4, DOGE -0.6 (%).
* 2x cost costs ~0.14 Calmar; fills 5 minutes late change nothing (daily signals). Look-ahead check (cut/random/x3/÷3) passed; deterministic.
* Rolling 12-month windows on dev at official size: min -13%, median +11%, 65% positive, worst in-window DD -15%.

## Risks / honest concerns
1. Only ~6 independent big trends in dev (2020 H2, Jan-Apr 2021, Aug 2021, Q4 2023); profit factor ~2.9 comes from a handful of months. A holdout with fewer clean trends gives a long drawdown (dev had a 25-month underwater spell, bleeding 18% at official size with long-side stop-outs).
2. Dev max DD of 20% is set by that chop; a different holdout path can exceed it, and Calmar = CAGR/DD is noisy for one 3-year path.
3. Long bias (shorts half size): a persistent bear market would hurt vs symmetric (alt2 hedges this at a lower dev Calmar).
4. Funding: longs pay about 10-15%/yr in bull phases; already in all numbers (the primary paid $34k funding vs $7.6k fees over dev at official size).
5. Selection: the family (breakout+ATR vs smooth signals) and short scale were picked on 2020-22; B beat A by ~0.5 Calmar there and also on 2023, so some optimism is unavoidable. Low leverage at official size (avg gross 0.22, max 0.78) - the 5x cap is irrelevant.
