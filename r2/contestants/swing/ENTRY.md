# SWING entries: Coinbase-premium flow follower

## Idea
Every hour, compare Coinbase's USD spot price with the Binance USDT perp price for BTC and ETH
(`bars.ext["cb_btc"]`, `["cb_eth"]` against `bars.close`). Z-score that premium against its own recent
past (EWMA windows of 48/96/168/336 hours) and smooth it over 3 or 6 hours. Each of the 16 window /
smoothing / threshold (0.5, 1.0) members goes long when z is above +threshold and short below
-threshold, and keeps its side until the opposite signal fires. The average of the members (-1..+1) is
the side and size for all six perps. Size is scaled by the basket's 14-day realised volatility, re-set
once a day at 00:00 UTC. Fills happen at hour marks, about 18 position changes per week over the six coins.

**Who pays and why it should continue.** When the premium is high, US spot buyers (Coinbase retail,
and ETF or institutional flow routed through Coinbase) are paying up compared with the offshore
perpetual market. The perps catch up over the next hours, and the reverse holds when Coinbase trades
at a discount. The traders paying us are offshore perp traders who price in US spot flow late. The
edge is a slow information-diffusion effect, not a microstructure one: it survives fills 30 to 120
minutes late (below). It holds as long as US spot flow and offshore leverage are separate pools, which
they have been through 2020-2025.

## Files
| file | NAME | what |
|---|---|---|
| strategy_primary.py | cb-premium-flow | All six perps, thresholds 0.5/1.0 |
| strategy_alt1.py | cb-premium-flow-majors | Same signal, BTC and ETH only (deepest books, least slippage in violent hours) |
| strategy_alt2.py | cb-premium-flow-patient | Same, thresholds 1.0/1.5: under half the trades, more robust to high costs |
| swing_premium.py | (helper) | Shared signal and volatility-scaling code |

## Parameters (primary)
WINDOWS (48, 96, 168, 336) h · SMOOTH (3, 6) h · THRESH (0.5, 1.0) z · VOL_DAYS 14 · VOL_CLIP 0.25-2.0 ·
REBALANCE None. The weights are hourly and change only when the ensemble side or the daily vol scale changes.

## Dev scorecard at official size (validate_entry.py, all PASS)
| | primary | alt1 majors | alt2 patient |
|---|---|---|---|
| official scale | 0.436 | 0.443 | 0.372 |
| CAGR / maxDD / Calmar 2020->H | +44.7% / -20.0% / **2.23** | +47.9% / -20.0% / 2.39 | +29.4% / -20.0% / 1.47 |
| Calmar 2022->H / 2023->H | 2.31 / 2.31 | 2.24 / 1.83 | 1.96 / 1.75 |
| **Calmar 2024->H** (CAGR, DD) | **2.28** (+34%, -15%) | 1.69 (+34%, -20%) | 2.23 (+32%, -14%) |
| Calmar 2025->H (CAGR) | 0.73 (+11%) | 0.22 (+4%) | 0.66 (+8%) |
| 2x cost Calmar | 1.33 | 1.23 | 1.14 |
| fills 5 min late Calmar | 2.23 (100%) | 2.20 (92%) | 1.41 (96%) |
| per year 2020..2025 | +28 +57 +46 +74 +60 +10% | +64 +45 +72 +42 +70 +4% | +8 +28 +47 +31 +61 +7% |
| trades / week | 17.8 | 6.2 | 7.7 |
| long share | 0.50 | 0.50 | 0.51 |

The primary passes every fund filter (Calmar 2.23 >= 0.8, recent 2.28 >= 0.5, 6/6 positive years,
2x-cost 1.33 >= 0.5, late 100% >= 70%, 5545 trades). Daily return correlation with BTC is -0.09, so this
is not long beta. Correlation between the entries: primary/alt1 0.88, primary/alt2 0.84.

## Robustness evidence
- **Latency (primary, official size):** filled 0 / 5 / 10 / 15 / 30 / 60 / 120 min late gives Calmar
  2.23 / 2.23 / 2.24 / 2.07 / 1.98 / 1.68 / 1.50. On 2024->H it stays between 2.10 and 2.45 at every lag.
- **Every coin pays on its own** (single-coin Calmar at its own 20% DD size): BTC 2.48, ETH 2.24,
  DOGE 1.38, ADA 1.09, XRP 0.73, SOL 0.60.
- **Parameter plateau** (engine, official size, Calmar 2020->H / 2x cost / 2024->H): windows 24-96
  2.28/1.04/1.40; windows 168-720 1.35/0.93/1.10; thresholds 0.25/0.5 2.59/0.91/2.19; thresholds 1/1.5
  1.47/1.14/2.23; smoothing 1-2 h 1.71/0.39/1.49; smoothing 6-12 h 1.72/1.15/1.22; one member alone
  (168 h, 3 h, 1.0) 1.59/1.16/2.45. Every neighbour is positive and above 1.3 Calmar.
- Volatility scaling raised Calmar from 1.53 to 2.23 with 7-, 14- or 30-day look-backs (2.22 / 2.23 / 2.06).
- An hourly vector test with no vol scaling shows the edge positive in every year 2020-2025 on all six coins.

## Risks (honest)
1. **The edge weakened in 2025.** 2025 made +10% at official size (Calmar 0.73). The 8-hour
   information coefficient fell from about 0.05-0.12 to about 0 in 2025 Q4, and the last months of dev
   were choppy (Sep -6%, Oct -3%, Nov +7%, Dec 1-15 -6%). If ETF-era flow keeps moving off the Coinbase
   order book, the signal may keep fading. The holdout could land anywhere from flat to the dev pace.
2. **Costs are the main sensitivity.** Official-size fees are $273k against about $0.8M of net profit (about a quarter of gross). Calmar is 1.33 at 2x cost
   and 0.60 at 3x cost. Alt2 is the cost-robust choice.
3. **Data dependency.** The signal needs the Coinbase hourly feed. A missing or stale `cb_*` value
   either freezes the members on their last side (missing) or creates a false premium (stale).
4. **One edge.** All three entries trade the same signal (correlation 0.74-0.88), so they are not three
   independent bets.
