# CROSS entry: beta-hedged alt-vs-BTC relative-strength trend

**Primary** `strategy_primary.py` (cross-ratio-trend). Alternates: `strategy_alt1.py` (slower/cheaper), `strategy_alt2.py` (70% ratio trend + 30% cross-sectional residual momentum).

## Idea
For each alt (ETH, SOL, XRP, ADA, DOGE) take its BTC-beta-residual log return (rolling 30d hourly beta) over 7, 10, 14, 20 and 30 days, normalise by its own volatility, and keep a +1/-1 state with a 0.25-sigma hysteresis band. The five states are averaged, alts get equal weight (gross 1), and a BTC leg removes the net beta. Four staggered books (48h update, offsets 0/12/24/36h) are averaged; engine REBALANCE="1D" re-sets exposures daily. Coins not yet listed or with too little history are simply absent (needs >= 2 alts).

## Why it should last
Relative strength between BTC and the alt complex trends for weeks (rotation of retail/leverage flows into and out of higher-beta coins; slow diffusion across thinly arbitraged assets). The other side of the trade is the participant who sells winners / buys laggards too early. Short-horizon (minutes to days) versions have gross edge below the 10 bps fee and were rejected.

## Dev scorecard (official size 0.622, dev max DD 20%, 2020-2023)
| | CAGR | maxDD | Calmar | trades/wk |
|---|---|---|---|---|
| 1x cost | 57.2% | -20.0% | 2.86 | 2.2 |
| 2x cost | 49.6% | -21.2% | 2.34 | 2.2 |
| fills 5m late | 57.6% | -19.9% | 2.89 | 2.2 |
Per year: 2020 +85%, 2021 +200%, 2022 +16%, 2023 -5%.

## Robustness evidence
- Look-ahead check (cut / random / x3 / div3): PASS; deterministic.
- Lookback plateau: single lookbacks 7-30d all Sharpe 1.5-2.0 (hourly sim), ensembles 2.0-2.5; 2-day and 45-90-day ones weaker.
- Update-clock phase (8 offsets): Calmar 2.3-3.1; the 4-phase average removes this luck.
- Beta window 360-1440h, vol window 360-1440h, hysteresis 0-0.5, update 24-72h: Calmar 2.7-4.4 on 2020-22.
- Works on every sub-universe tested: dropping DOGE, SOL, ETH or XRP+ADA leaves Sharpe 1.5-2.1 (dropping SOL and DOGE together: 1.5).
- Reversal sign is deeply negative at every horizon (so the effect is momentum, not noise).

## Risks
- Dev is dominated by 2020-21 alt seasons; 2022-23 earned little (+16%, -5% at official size). Expect holdout Calmar well below 2.9.
- Survivorship: the six coins are survivors; the "long outperforming alt" side did most of the work (short-the-laggard side alone: Sharpe 0.7, negative in 2021).
- Funding on net long-alt/short-BTC exposure is a persistent drag (~$43k vs $89k fees at official size).
- Only 6 coins and ~4 years: statistical power is low.
