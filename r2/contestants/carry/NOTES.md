# CARRY research notes (what I tried, failures included)

## Setup
- Quick daily lab (`lab.py`): close-to-close returns, positions from the day close earn the next day,
  funding charged as 3 x the daily mean of the last-settled rate, 10 bps on turnover.
- Engine checks (`eng.py`, `loo.py`, `dd.py`): the official engine at official 20%-DD size, 2x cost,
  1-bar-late fills, 2024+ and 2025+ starts.
- The lab understates the engine's 5-minute drawdowns (unit-gross DD -28% in the lab vs -39% in the
  engine for the daily book), so the final choices were made on engine numbers.
- Sharpe below is lab, unit gross, 2020 -> H. "2x" = 2x cost.

## Funding facts on dev
- Funding sits at the 0.01%/8h default most of the time.
- Mean annualised funding by year:
  - 2021: 30-50%
  - 2022: about 0 (SOL -13%)
  - 2024: about 13%
  - 2025: about 0-5%
- Cross-coin dispersion (std of the 14d mean, in bp): 2020-22 1.0-1.5; 2023 0.47; 2024 0.18; 2025 0.25.

## Results
| idea | lab Sharpe (2024+) | verdict |
|---|---|---|
| TS trend 20/50/100d, equal weight | 0.49 / 1.00 / 0.47 (2024+ 0.2-0.4) | weak recently; long-beta driven |
| XS carry alone: short high funding, L 1/3/7/14/30d | -0.04 / 0.50 / 0.46 / 0.52 / 0.45 | weak; 2020 and 2025 negative |
| XS carry inverted (long high funding) | all negative | carry sign confirmed |
| TS fade own funding (short when funding > default) | -0.35 to -0.6 | fails: in time series, high funding = trend, not reversal |
| TS fade funding z-score > 1 | negative | fails |
| Basket long/short on aggregate funding z (fade or follow) | -0.8 to +0.3 | fails |
| Coinbase-vs-Binance BTC premium, basket follow, z of 1/3/7d | 0.39 / 0.04 / -0.24; 2025 strongly negative | fails |
| XS momentum 7/14/30/60/90d | 0.16 / 0.91 / 1.06 / 0.72 / 0.68 | 30d best; real but alone Calmar 0.7 at official size |
| **XS momentum + 0.5-1.0 x XS carry (ranks)** | 1.2-1.45 across mom 14-60 x carry 7-30 | **chosen family**; wide plateau |
| Ensembles mom 20/30/45 + carry 7/14/30, EMA 3 | 1.37-1.45 (2024+ 1.56) | chosen |
| Risk-adjusted momentum (return / vol) | 1.26 | worse |
| Inverse-vol weighting of the XS book | 1.20 | worse |
| Hold-k days instead of EMA | hold2 1.46, hold3 1.41, hold7 1.15 | EMA preferred (calendar-safe, smoother) |
| Funding change (rising/falling) as an extra XS factor | 1.20-1.43; 2025 worse | rejected |
| Funding vs own history (crowding vs self) | 0.81 | rejected |
| Carry by magnitude (bp spread, clipped) instead of rank | 0.5-1.0 | rejected: ranks are robust to 2020-21 outliers |
| Top-2 / bottom-2 instead of linear ranks | 1.04 | rejected |
| Extra XS factors (volume surge, low vol, funding vol, lottery/max return, skew, 52w-high) | none robustly better; lottery and low-vol alone negative | rejected |
| XS short-term reversal 1-5d | -0.7 to -1.05 (turnover) | rejected |
| Intraday per-coin stop at 2-5 daily sigmas against (engine) | dev Calmar 1.24-1.71, but 2024+ fell 2.94 -> 1.5-1.9 and 2025 went negative | rejected: stops cut recovering positions |
| Vol targeting on the book's own returns (engine), single window | L30 1.88, L60 1.39, L90 1.79 | too noisy; averaged-window version kept as alt2 |
| Cadence of the same book (engine, dev Calmar) | 1D 1.42, 8h 1.47, 6h 1.54, 4h 1.84, 2h 1.79, 1h 1.40 | 4h chosen; funding settles every 8h, 4h reacts within a settlement |
| Decision hour of the daily book (lab) | 00h 1.44, 06h 1.37, 12h 1.34, 18h 1.54 | not timing luck |
| Trend overlay on the XS book (alt1) | 4h engine: Calmar 2.27 vs 1.84 | gain mostly 2021; kept as an alternate |

## Worst dev drawdowns of the daily primary (engine, scale 0.46)
- 2021-01-29/30: -20%. Short XRP (-0.25) into the retail XRP pump; this sets the official scale.
- 2021-01-02/07: -18%.
- 2020-11/12: -14%.
- 2020-02/04: -14%.
- 2023-06/09: -11%.
- 2024-2025: nothing worse than about -8% at official size.

## Concerns
- 6 coins is a thin cross-section. One squeeze dominates the drawdown.
- 2025 was the weakest year: low funding dispersion, so carry is noisy.
- Dev Calmar leans on 2021 (+136%). The recent views (2024+ 2.92, 2025+ 1.05) are the more honest guide.
