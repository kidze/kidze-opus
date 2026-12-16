# CARRY entries (round 2)

## Primary: `strategy_primary.py`, NAME `xs-mom-carry`
**Idea.** A market-neutral cross-section of the 6 coins, re-scored every 4 hours (fixed UTC grid).
Each coin gets: score = mean rank of its 20/30/45-day return (momentum) + 0.75 x mean rank of LOW
7/14/30-day average funding (carry). The score is smoothed with a 3-day EMA. Ranks are centred, so
the book is always dollar-neutral (about +0.5 long and -0.5 short). It is scaled to gross 1 and
rounded to 0.02 steps. REBALANCE = None.

**Who pays and why it should keep working.**
- Carry: the coins whose longs pay the most funding are the crowded, levered-long ones. We short them,
  collect their funding and lean against the crowd. We own the coins nobody pays to hold. The
  engine's funding ledger shows it: at official size the book *received* about $10k of funding on dev.
- Momentum: slow-moving capital rotates between large caps over weeks.
- The two signals are slightly negatively correlated (daily P&L corr about -0.2). Most coins with high
  funding have just rallied, so carry vetoes the most crowded momentum longs. Momentum stops carry from
  shorting a coin in a real breakout. Each alone is mediocre: momentum-only dev Calmar 0.73,
  carry-only Sharpe about 0.7. Together dev Calmar is 1.84.
- The edge comes from relative crowding, not from direction, and it is not long beta (daily corr with
  the equal-weight basket about 0.13). Perp funding will keep existing and retail will keep crowding
  into the hot coin, so the premium has a structural payer.

**Dev scorecard at official size** (scale 0.580, so dev max DD is 20%; from the validator)
| view | CAGR | max DD | Calmar |
|---|---|---|---|
| 2020-01-01 -> H | +36.8% | -20.0% | **1.84** |
| 2x cost | +32.1% | -20.0% | 1.60 |
| fills 5 min late | +36.8% | -20.6% | 1.78 |
| from 2022 | +20% | -12% | 1.65 |
| from 2023 | +26% | -12% | 2.08 |
| from 2024 (recent) | +24% | -8% | **2.92** |
| from 2025 | +8% | -8% | 1.05 |

Per year: 2020 +31%, 2021 +136%, 2022 +6%, 2023 +30%, 2024 +40%, 2025 +8%. Every year is positive.
Trades: 2.0 per week (episodes); 624 trades. Validator PASS: look-ahead (32 checks), determinism.

**Robustness.**
- Parameter plateau (engine, official size, dev Calmar / 2024+ Calmar):
  - carry weight 0.5: 1.26 / 2.66; 0.75: 1.84 / 2.92; 1.0: 1.79 / 2.87
  - EMA 2 days: 1.88 / 3.14; 5 days: 1.27 / 2.62
  - momentum lookbacks 14/30/60: 1.33 / 2.04; carry lookbacks 3/7/14: 1.86 / 3.14
- Cadence:
  - daily: 1.42 / 2.94
  - 8h: 1.47; 6h: 1.54; 4h: 1.84; 2h: 1.79; 1h: 1.40
  - In the daily lab, the decision hour (00/06/12/18 UTC) gives Sharpe 1.34-1.54.
- Leave one coin out (dev Calmar / 2024+ Calmar):
  - no BTC 1.58 / 3.06; no ETH 1.30 / 1.15; no SOL 0.79 / 3.32
  - no XRP 1.40 / 1.35; no ADA 1.29 / 2.00; no DOGE 1.43 / 2.01
  - Positive in every case.

**Risks.**
- Only 6 coins, so a single-coin squeeze sets the drawdown. The dev max DD (the one that fixes the
  official scale) is 2021-01-29/30: short XRP during its retail pump.
- 2025 was weak (+8%): funding dispersion collapsed (cross-coin funding spread about 1/5 of
  2020-22) and carry ranks became noisier.
- If the holdout looks like 2025, expect roughly +5-15% with a single-digit drawdown, below the
  owner's 30% aim. At this size the -35% gate is far away.
- Funding-rule changes (caps, interval changes) would weaken the carry leg.

## Alt 1: `strategy_alt1.py`, NAME `xs-mom-carry-trend`
The primary book plus a 0.25-weight per-coin 50-day trend overlay (sign of close vs 50-day mean,
vol-scaled to 50%/yr per coin, /6). It adds a symmetric directional leg.
- Official scale 0.591: CAGR +45.5%, DD -20%, Calmar **2.27**; 2x cost 1.96; 5 min late 2.14.
- Recent: 2024+ Calmar 2.61, 2025+ Calmar 1.04.
- Every year positive: 2020 +41%, 2021 +186%, 2022 +6%, 2023 +36%, 2024 +45%, 2025 +10%. 2.2 trades/wk.
- Most of its dev gain over the primary is 2021. Recent Calmar is a bit lower than the primary's.

## Alt 2: `strategy_alt2.py`, NAME `xs-mom-carry-voltarget`
The primary book scaled to 40%/yr volatility of its own past daily returns (mean of 30/60/90-day
estimates, cap 3x, 0.25 steps; the scale applies from the next UTC day). It aims at more return in calm
regimes.
- Official scale 0.492: CAGR +38.9%, DD -20%, Calmar 1.94; 2x cost 1.57; 5 min late 1.92.
- Recent: 2024+ CAGR +35%, Calmar 2.28; 2025+ Calmar 0.48.
- Every year positive: 2020 +47%, 2021 +62%, 2022 +7%, 2023 +54%, 2024 +67%, 2025 +7%.
- Higher return when calm, but it levers into regime turns (2025). The single-window vol choices are
  noisy (L60 gives 1.39, L30 gives 1.88), hence the 30/60/90 average.

All three share the same core, so their daily returns are highly correlated: pick one, not several.
