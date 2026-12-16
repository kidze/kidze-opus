# SWING research notes (what I tried, failures included)

All work used `load_dev()` only. The research scripts are in
`research/` (they read hourly caches built by `prep.py`, since deleted; `explore*.py` are hourly vector tests on log returns with 10 bps per unit of weight
change; `cand_*.py` plus `evalw.py` run the official engine at the 20%-DD size).

## Short-horizon ideas that failed (hourly vector tests, 2020-2025)
- **Hour-of-day seasonality** (basket): the best hours (21-22 UTC, about +4 bps/h, t about 2) are too
  small for a 20 bps round trip and flip sign across years.
- **Day-of-week:** no stable sign across years.
- **Cross-sectional reversal** among the six coins (lookbacks 4/24/72 h, holding 4/24 h): strongly
  negative after costs (Sharpe -1.3 to -5.5). **Cross-sectional momentum** (72-336 h lookbacks):
  Sharpe 0.3-0.7, decaying to about 0 or negative in 2024-25. Rejected.
- **Funding contrarian** (short coins whose 3-day funding is above 1-3 bp per 8h, long when negative)
  and cross-sectional funding: negative or zero.
- **Funding-settlement hours** (00/08/16 UTC), split by high and low funding: differences of a few bps
  per hour, below costs.
- **Shock reversal / continuation** after 4 h basket moves beyond 2.5-3.5 sigma, held 12-24 h: mostly
  negative. The best cell (+0.4 Calmar) lives in a handful of crash events, so I ignored it.
- **Time-series momentum** on the basket (24/72/168 h): weak (Calmar 0.36-0.53 before vol scaling).
- **S&P 500 day return / crypto-minus-SPX gap** -> next 24 h: no consistent sign by year.
- **Fear & Greed quintiles** -> next 72 h: flips sign by year.
- **Stablecoin supply growth** (1/3/7-day, z-scored) -> 1/3/7-day returns: IC flips sign by year
  (a strong 2024 only).

## What worked: the Coinbase premium (cb_btc/cb_eth vs the Binance perp)
- Premium z (vs 7-day mean) deciles -> BTC 8 h forward: monotonic from -24 bps to +23 bps. The
  high-minus-low spread is positive in all 6 years on all 6 coins (one exception: SOL 2020, its listing
  year), but it shrinks over time (BTC 8 h spread 67, 60, 56, 19, 35, 10 bps for 2020-2025).
- Ensemble of 16 hysteresis members (4 windows x 2 smoothings x 2 thresholds) beat every single
  member on stability. Plateau checked in the hourly test and in the engine (see ENTRY.md).
- **Volatility scaling** (basket 14-day realised vol, re-set daily): official Calmar 1.53 -> 2.23. Per-coin
  vol scaling gave 1.98, so I kept the basket version.
- Tried and **rejected**:
  - premium signal filtered to agree with the 3/7-day trend (Calmar fell sharply, because of extra switching);
  - weekdays only (weekends carry a large share of the edge);
  - a relative ETH-vs-BTC premium pair trade (zero);
  - coarser position steps / dead-bands (no gain: members already switch in pairs);
  - each coin's own premium for BTC/ETH (2.22 vs 2.23, no gain);
  - slower smoothing 6/12 h (1.72);
  - dropping funding-crowded shorts (too small to justify a rule).
- Latency: the edge survives fills up to 2 h late (Calmar 1.50), so it is not a 5-minute artefact,
  and a 1 h timestamp error in the Coinbase series could not explain it.

## Concerns I could not resolve in the time
- 2025 is the weakest year (+10%); Q4 2025 shows about zero IC. The edge may be fading as US demand
  moves to ETFs that settle off the Coinbase order book.
- Faster variants (windows 24-96 h, thresholds 0.25/0.5) did better in 2025 but are cost-sensitive.
  I did not pick them on 2025 alone, to avoid tuning to the most recent year.
- I found no second, independent short-horizon edge, so all three entries share one signal.
