# BREAKOUT entries (volatility regimes + breakouts)

Primary `strategy_primary.py` = **bo-expansion-blend**; alt1 `strategy_alt1.py` = Donchian half only; alt2 `strategy_alt2.py` = Keltner half only. All pass `validate_entry.py`. REBALANCE = "1D".

## Idea
Breakouts of multi-day ranges on 4h bars, long AND short, six coins, taken only while volatility is *expanding*
(ATR 5-10 bars vs ATR 30-60 bars > 1.0-1.1). Two different breakout definitions averaged 50/50:
Donchian (close beyond prior N-bar high/low, N = 40/80/160 bars; exit when close crosses the 0.5/0.75/1.0 x N opposite extreme) and
Keltner (close beyond EMA(20/40/80/160) +/- 1 or 2 ATR; exit at EMA -/+ 1 ATR). Position = average direction over all
components (a "vote", so sizes are 0..1), x inverse daily vol (target 2% / 30d vol, cap 3x), then a **portfolio vol cap**
(trailing 60d covariance; weights scaled down when the book's predicted daily vol > 4%, rounded to 0.1 steps).
Whole thing is computed on four 4h grid phases (0/1/2/3 h offsets) and averaged, so no result hangs on the UTC alignment.

## Why it should last
Who is on the other side: stop-loss and liquidation flow, late trend-chasers and slow-moving allocators; moves that break a multi-day range while
bar ranges are expanding tend to be news / flow shocks that keep going over days (an event study of range-expansion bars showed
positive continuation at 1-4 day horizons in all three years). Chop is handled by the expansion gate, the slow exits and the
vol cap (risk shrinks when the book is volatile). Turnover is low (~2 trades/week for the book), so costs and 5-minute-late fills barely matter.

## Parameters (nothing fitted per coin; the same for all 6)
4h bars; Donchian N 40/80/160, exit ratio 0.5/0.75/1.0; Keltner EMA 20/40/80/160, k 1/2, exit 1 ATR; ATR(14) for bands; expansion filters
(5,30,1.1) (5,60,1.1) (10,30,1.0) (10,60,1.0) averaged; vol target 0.02, window 30d, cap 3; portfolio vol cap 0.04, cov window 60d.

## Dev scorecard (official size, 20% dev max DD; window 2020-01-01..2023-12-31)
| entry | scale | CAGR | maxDD | Calmar | trades/wk | 2x cost (CAGR / DD / Calmar) | 5m late Calmar | per year 20/21/22/23 |
|---|---|---|---|---|---|---|---|---|
| primary blend | 0.319 | +53.4% | -20.0% | 2.67 | 2.4 | +46.1% / -22.6% / 2.04 | 2.49 | +89 +71 +29 +33 |
| alt1 Donchian | 0.257 | +43.2% | -20.0% | 2.16 | 1.6 | +38.8% / -21.3% / 1.82 | 2.01 | +72 +57 +16 +35 |
| alt2 Keltner | 0.295 | +46.9% | -20.0% | 2.35 | 2.9 | +38.7% / -24.0% / 1.62 | 2.21 | +75 +65 +36 +19 |

## Robustness evidence
* Design was chosen on 2020-2022 only (Calmar ~3.0 for the primary at that stage); 2023 was then a genuine check: +33% at the same size, own DD -19% (Feb-Jun 2023 chop), Calmar 1.7. Chop is the weak spot.
* Every coin alone has positive Calmar at its own 20% size for the primary (0.5-1.5); leaving any one coin out keeps Calmar 2.1-2.5. 13 of 16 quarters positive.
* Parameter plateaus (2020-22): lookbacks 30-180, exit ratios, filter windows/thresholds, pvol 0.02-0.06, vol window 15-60, cov window 30-120 all land between ~1.7 and ~4 (median ~3); no cell was picked, the entries average over them. Time-shifted 4h grid (offset 1/2/3 h) alone gives 2.6-3.0 vs 4.2 at offset 0 -> the "lucky alignment" was removed by phase averaging.
* Two different breakout definitions (Donchian, Keltner) both work; 2h and 1h time-equivalent versions work less (3.6, 2.6) but positive.
* Ablations (Donchian, 2020-22): no expansion filter 2.0 (vs 3.2), no portfolio vol cap 1.65, long-only 1.45 (shorts earn in 2022, lose in 2021).
* Look-ahead check passes (cut / random / x3 / div3). Determinism passes.

## Risks
Trend-following in disguise: a long chop year (like Feb-Jun 2023) costs about the 20% budget; shorts lose in bull runs; the expansion gate and the vol cap were tuned on a few years with ~250-500 trades, so the edge is likely smaller out of sample (my guess: Calmar 1-2 instead of 2.7). Strong correlation with other trend entries. Funding is a cost on the long side in bull markets (included).
