# REVERT - lab notes (what was tried, including failures)

Lab = 2020-2022 for exploring; 2023 looked at only through aggregate scorecards of already-chosen candidates
(so 2023 is NOT pristine: I saw it while choosing the final sizing/cap variants. Be honest about that).
All numbers are dev only (bars before 2024-01-01), costs 10 bps/fill + funding.

## Event study first (before any backtest)
Pooled fwd returns after return z-score extremes (z = return over L bars / (sigma * sqrt(L))), 1h and 4h bars, six coins, 2020-2022:
- Up-moves do NOT revert: after +2..+5 sigma moves the next 12-48h average is further up (short side loses 50-400 bp). Crypto in this sample
  is momentum on the up side and overshoot on the down side. Short side of every fade tested: no edge (Calmar ~0 or negative;
  also with "below 28d SMA" filter, 1h/15m, L=1/4).
- Down-moves: the bounce exists but is tiny at 2 sigma (13-25 bp gross, below the ~25 bp cost) and grows with the SIZE of the drop:
  event table (4h drop, alts): 6-8% -> +50 bp, 8-12% -> +210 bp, >12% -> +670 bp after 4h. Low-vol events (<0.7%/h sigma) have zero edge.
  => the edge is large dislocations in absolute terms; the z-score alone is not enough (z-only Calmar 2.9 vs z+drop 3.6), the drop alone is not enough (1.9).
- BTC and ETH have no bounce edge (BTC avg trade -0.6%, ETH +1%); SOL/XRP/ADA/DOGE each have one -> entry coins = those four (ex-ante reason: thin books overshoot).

## Things that FAILED (do not retry)
| idea | result |
|---|---|
| RSI/IBS/Bollinger style 2-3 sigma fades on 1h/4h, any coin | gross edge 10-25 bp < costs |
| Cross-sectional reversion (long laggard / short leader vs basket), 1h-4h-1d | momentum beyond 3h; reversion only <3h and ~20-40 bp gross |
| ETH/BTC and alt/BTC spread z-score pairs (72h-336h windows) | Calmar -0.26 in every cell, every year negative |
| Short the rip (any threshold, any filter) | no edge |
| Stop-losses (1.5-2.5 sigma) and take-profits (1-2 sigma) on the flush long | worse than a pure time stop in 90% of cells (stops sell the retest low) |
| Market-wide filter (BTC also down / basket mean z) | no consistent benefit; idiosyncratic alt dumps bounce too |
| "Wick reversal" confirmation entry (lower wick >2-5% on 15m/1h after a drop) | positive but fragile: good only for T=12 bars, bad for T=36+ (Calmar 0.1-1.6) |
| Multi-day oversold bounce (1d/3d/7d z, 1-14d hold) | huge in 2020-21, negative in 2022 (bear): regime bet, dropped |
| Buy-the-dip only in an uptrend (price > SMA50/100d) | positive but Calmar 1.4-1.9 and 2022 ~0: strictly worse than unconditional |
| Re-entry lock-out after a failed bounce (global, 3-8% loss, 6h-3d) | lowered Calmar (3.6 -> 2.8-3.5); the worst DD is an intra-hour flash crash, not a repeat entry |
| Look-backs >= 12h / hold >= 1 day | edge fades (Calmar 0.4-1.4) |

## What worked and why it was kept
- Flush bounce: forced liquidations on perps overshoot on thin alt books; whoever buys the flush is paid for liquidity. Edge sits in the first 1-4 hours.
- Sleeves (1h/2h/4h/6h look-backs) = scaling in as the flush deepens + several independent trigger clocks; no single look-back is special.
- Inverse-vol sizing (weight ~ 1/two-week vol, clipped 0.5-2x): consistently +0.5..0.9 Calmar in every neighbouring cell and every year.
- Exposure caps (sum of raw weights 3.0 = 10 position slots, 0.9 per coin = 3 slots): costs ~0.6 Calmar on dev (4.5 -> 3.95) but the uncapped
  strategy would hold 2.1x gross at the official scale in a deep multi-coin flush (the capped one 1.2x). Chosen on tail risk, not on dev fit.

## Honest process log
- v1 (all 6 coins, z-only, no drop floor) Calmar 1.5-2.5; + drop floor -> 3; + alts only -> 3.6; + inverse-vol -> 4.5; + caps -> 3.95.
- Parameters were chosen at the CENTRE of a plateau, not at the best cell (the best cell of the 81-cell grid is 4.9; central 3.95; grid mean ~3.1).
- The dev max drawdown (the 20% sizing anchor) is one event: 2021-05-19, ~65 minutes, all alts still falling after entry. Sizing is therefore
  set by one flash crash; a deeper or longer knife in 2024-26 means a drawdown above 20% at the official size.
- The "fill one bar earlier" cheat is catastrophic (Calmar < 0) while a 5-minute-late fill still earns (Calmar 2.7): the edge is the bounce right after the
  lowest close, so late/slow execution costs ~25-30% of CAGR; 30-60 minutes late kills most of it (tested on the uncapped v2: 30m -> Calmar 2.1, 60m -> 0.9).

- Summing primary + alt2 into one entry: Calmar 3.88 vs 3.95/3.65 separately (they trade the same flushes), so no combined entry was built.
