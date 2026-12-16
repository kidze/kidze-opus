# REVERT - entry sheet (family: mean reversion / overreaction fades)

Entries (all validated: `scripts\validate_entry.py` = PASS, look-ahead / determinism clean):
| file | idea | dev official (20% DD size) |
|---|---|---|
| `strategy_primary.py` (revert-flush-bounce) | long-only liquidation-flush fade on SOL/XRP/ADA/DOGE, 4 sleeves, 3-4h time stop | CAGR +79.0%, maxDD -20.0%, Calmar 3.95, 2.0 trades/wk |
| `strategy_alt1.py` (revert-flush-fast) | same idea, 30m-2h look-backs, 1.5-2.5h holds (faster, more trades) | CAGR +47.2%, DD -20.0%, Calmar 2.36, 2.8 trades/wk |
| `strategy_alt2.py` (revert-flush-deep) | only very large flushes (z>=5, drop 9-14%), 4-6h holds | CAGR +73.0%, DD -20.0%, Calmar 3.65, 0.7 trades/wk |

## Idea and why it should last
Perpetual-futures longs get force-liquidated in cascades. On thin-book alts the price overshoots the "fair" level, and whoever has capital at that moment is paid
for providing liquidity: the average flush is followed by a +300 bp rebound in the first hour (median +265 bp, +390 bp by 4h; 78% of trades win).
The other side of the trade is a forced seller who does not choose the price. It is NOT a generic "buy dips" rule: the same z-score without a large absolute
drop has no edge (costs 20-25 bp), up-moves do not revert at all (momentum), BTC/ETH have no edge (deep books absorb the flush) and the placebo tests below
destroy the result. The edge scales with the size of the dislocation, which is why costs (fixed in bp) are cleared.

## Rule (primary)
For each of SOL, XRP, ADA, DOGE on the 5m grid, 4 independent sleeves (look-back L bars, min drop, hold bars):
(12, 6%, 36), (24, 8%, 48), (48, 9%, 48), (72, 10%, 48) = 1h / 2h / 4h / 6h.
- Trigger at a bar close: log-return over L bars <= -min drop AND z = ret_L / (sigma_5m * sqrt(L)) < -4, with sigma_5m = std of 5m log returns over the last 2016 bars (1 week).
- Enter long at that close; hold exactly `hold` bars (time stop; no price stop, no take-profit - both tested and worse); cooldown = hold bars per sleeve and coin.
- Size at entry = 0.3 * clip(0.0029 / sigma_2wk, 0.5, 2.0) (inverse volatility; 0.0029 = frozen reference), constant while held (no rebalancing; REBALANCE=None).
- Caps: sum of raw weights <= 3.0 (about 10 position slots), <= 0.9 per coin. Max raw gross 3.0 -> 1.2x at the official scale 0.402.
- Parameters: one family of 4 (look-back, drop, hold) triples that scale together, z-threshold 4, two vol windows, two caps; everything else is fixed by construction.
alt1 / alt2 use the same code with (6,4.5%,18),(12,5.5%,24),(24,6.5%,30) z>=4.5 and (24,9%,48),(48,11%,60),(72,12%,72),(144,14%,72) z>=5.

## Dev scorecard (primary; official scale 0.402; 2020-01-01 -> 2024-01-01; funding charged)
| case | CAGR | max DD | Calmar | trades/wk |
|---|---|---|---|---|
| 1x cost | 79.0% | -20.0% | 3.95 | 2.0 |
| 2x cost (20 bp/fill) | 72.2% | -20.0% | 3.60 | 2.0 |
| fills 5 min late | 57.5% | -21.5% | 2.67 | 2.0 |
| 2x cost + 5 min late | 51.5% | -21.9% | 2.35 | 2.0 |
| fills 15 min late | 45.8% | -17.7% | 2.58 | 2.0 |
Per year (1x): 2020 +48%, 2021 +251%, 2022 +44%, 2023 +37%. Win rate 78%, profit factor 5.5, median trade +2.9%, in market 3% of the time, worst month -3.2% (official size), 79% of months positive, Sharpe 2.5.
Half-years (8): all positive; weakest 2022-H2 +3% (dev-sizing, Calmar 0.4); strongest 2021-H1.
Per coin alone (same scale): SOL Calmar 3.9, DOGE 2.2, XRP 1.5, ADA 1.5; every coin positive in every year except DOGE 2020 (+1%).

## Robustness evidence
- Parameter plateau (81 cells: z-threshold 3.5/4/4.5 x drop floors x0.75/1/1.25 x holds x0.67/1/1.5 x sigma window 1d..2wk): Calmar min 1.92, median 2.73, mean 2.75,
  max 3.95 (my chosen cell is the top of the grid - expect ~2.7 not 3.95); 95% of cells > 2; 79 of 81 cells positive in all four years (the two exceptions are -1% in 2022).
- Placebo: the same weights shifted by 1/3/7/14/30/90 days: Calmar -0.19..+0.08. Same trades SHORTED: -57% CAGR (win rate 17%).
- Concentration (honest): the 10 best trade days = 50% of P&L, 20 best days = 68%. Without the best 10 days Calmar is 2.2, without the best 20 days 1.5 (still positive every year).
- Cost: 2x cost costs only ~9% of CAGR (trade size is small relative to the move). Latency: a 5-min late fill costs ~27% of CAGR; 30 min late kills most of it.
  A fill one bar EARLIER than the signal (impossible look-ahead) gives Calmar < 0: the edge is the rebound that starts right after the low close.
- Entire sample is 3 regimes: bull (2020-21 H1), bear (2022), range/recovery (2023); the edge was positive in each. Short side, majors, multi-day and pairs ideas were tested and rejected (NOTES.md).

## Alternates (same 81-cell plateau test)
- alt2 (deep): Calmar min 1.50 / median 3.07 / max 4.85, no cell with a negative year, all 8 half-years positive, 2x cost Calmar 3.49, 5-min late 2.23; but only 0.7 trades/wk (149 in 4 years) -> noisier on a short holdout.
  By plateau median alt2 (3.07) is sturdier than the primary (2.73); the primary has 3x more events and better latency tolerance (late-5 Calmar 2.67 vs 2.23). Primary + alt2 summed = no gain (3.88): same events.
- alt1 (fast): median 2.17, max 2.98, 5 cells with a negative year, hurt most by latency (late-5 Calmar 1.50, 15 min late 1.04). Weakest; offered for diversification of timing only.

## Risks / what would make it fail
1. Single-event sizing: the 20% dev DD that sets the official size is one flash crash (2021-05-19, ~65 min). A longer or deeper cascade in 2024-26 means DD above 20%.
2. Fat tails / concentration (above). Few big days make the year; a sample with fewer flushes trades rarely and earns little.
3. Fill timing: the backtest fills at the trigger bar's close. Slower fills lose a lot.
4. Regime drift: alt books may be deeper after 2023 (less overshoot) or listing changes; absolute drop floors (6-10%) would then trigger less often (lower CAGR, not a blow-up).
5. Coin selection (SOL/XRP/ADA/DOGE) is partly hindsight: the six coins are today's survivors; a delisting-type crash would hurt one leg (per-coin cap 0.9 raw = 0.36 at scale).
6. 2023 was not pristine (seen in aggregate when choosing the cap/size variant).
