# ZOO - indicator zoo ensemble

Entries (all PASS `validate_entry.py`): `strategy_primary.py` (zoo-ensemble-37), `strategy_alt1.py` (zoo-top8-breakout), `strategy_alt2.py` (zoo-ensemble-37-hedged). Code: `zoolib.py` (40 indicators, numba), `zoocore.py` (ensemble builder).

## Idea
Implemented 40 classic free indicators (SuperTrend, Ichimoku, Squeeze Momentum, WaveTrend, QQE, Hull MA, KAMA, Chandelier, PSAR, Vortex, Aroon, ADX/DMI, TRIX, Fisher, Connors RSI, STC, Elder Ray, Heikin-Ashi, Donchian, Keltner, MACD, StochRSI, Williams %R, CCI, Coppock, KST, Bollinger break/revert, RSI trend/revert, AO, EMA/TEMA cross, SMA filter, ROC momentum, OBV, MFI, CMF) with their classic rules, on 1h/4h/1D, all 6 coins, each with its classic parameters plus a neighbourhood (every parameter x0.67 and x1.5).
Survivors (37 members = indicator x timeframe, 4h and 1D only) are averaged: each member's long vote and short vote is averaged over its parameter neighbourhood, then over members. Weight per coin = (long vote - k*short vote) / n_listed_coins * clip(0.8/daily_vol(30d EWMA), 0, 3), held inside a 0.03 band to cut churn. k = 0.5 (primary). Signals decided at HTF closes, visible via `to_5m` only after the bar closed.

## Why it should last
Who is on the other side: slow money chasing / capitulating into multi-week crypto trends (momentum / time-series trend premium; documented across crypto and other assets). Fast indicators agree with slow ones only when a trend is real, so the vote average is a conviction measure. Inverse-vol sizing equalises coin risk (otherwise 2021 SOL/DOGE dominated everything). Shorts at half weight: dev shows no stand-alone short edge (a pure short leg lost in 2020, 2021, 2023), they are an insurance premium for a bear regime and they earn positive funding.

## Parameters (frozen)
members = 37 (list in `zoocore.MEMBERS_ALL`), k = 0.5, vol target 0.8 (irrelevant after official sizing), span 30, cap 3, band 0.03, REBALANCE None.
alt1: 8 members (Ichimoku 1D/4h, Keltner 1D/4h, BB-breakout 1D, SMA-filter 4h, WaveTrend 1D, Aroon 1D), k 0.5 - chosen greedily on 2020-22 (dev-flattered).
alt2: primary with k = 0.75.

## Dev scorecard (engine, official 20% DD size, 1x cost -> 2x cost -> 5-min-late fills)
| entry | CAGR | maxDD | Calmar | tr/wk | 2x cost Calmar | late Calmar | per year 20/21/22/23 |
|---|---|---|---|---|---|---|---|
| primary | +58% | -20% | 2.91 | 3.6 | 2.42 (CAGR 54%, DD -22%) | 2.59 | +105 / +99 / 0 / +53 % |
| alt1 | +88% | -20% | 4.41 | 3.4 | 3.61 | 3.87 | +147 / +178 / +5 / +74 % |
| alt2 | +58% | -20% | 2.92 | 3.8 | 2.22 | 2.51 | +115 / +87 / +12 / +40 % |
Official sizes: primary 0.685, alt1 0.936, alt2 0.730. Funding paid is large for a long-biased book (about $74k on the primary over dev) and is inside these numbers.

## Robustness evidence
- Plateau: median over all indicator cells on 1D long side: 94% of cells have positive 2020-22 CAGR and 100% positive 2023; 4h 92%/98%; 1h 67%/48% (1h dropped). Ensemble dev Calmar is 3.2-3.8 (lab) for vol span 14-90, cap 1.5-3, band 0-0.05, vote exponent 0.7-3.
- Selection does not carry much of the result: choosing members on 2020-21 only gave 2022 -7% and 2023 +75% (Calmar 3.25), vs 3.35 for a plain average of all 76 indicator groups; 30 random 37-member subsets gave 2023 Calmar 3.24 +/- 0.46 (selected set 3.50). The edge is the family, not the pick.
- Every coin works alone (dev Calmar BTC 1.6, ETH 2.1, SOL 3.4, XRP 0.95, ADA 1.9, DOGE 1.2); dropping any one coin leaves dev Calmar 2.9-3.9. Leave-one-member-out Calmar 3.6-3.8 (A), 2.9-3.3 (2023).
- Look-ahead check passes (cut, random, x3, /3) for all three entries.

## Risks / honest concerns
1. Dev is dominated by the 2020-21 crypto super-cycle; a long-biased trend book is exactly what it paid. Holdout Calmar will very likely be far below dev 2.9; my own guess for the primary is 0.5-1.5.
2. Only one bear year in dev (2022). The short half-weight is insurance, not demonstrated alpha: it cost about 40% of 2023's return.
3. 1h indicators and all mean-reversion indicators (Connors, RSI 30/70, StochRSI, Williams, BB revert, MFI) failed after 10 bps costs; long/short naive per-indicator rules are mostly poor (median 1D cell dev Calmar 0.34).
4. Band-hold makes results path-noisy (+/-0.3 Calmar between band 0.015 and 0.05).
5. Alt1 is greedy-selected on dev: expect the largest dev-to-holdout shrink.
