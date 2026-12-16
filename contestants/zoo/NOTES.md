# ZOO notes - what was tried

Workflow: `zoolib.py` indicators -> `sweep.py` (every indicator x cell x {1h,4h,1D} x {long-short, long-only} x 6 coins, equal-weight portfolio of per-coin HTF sims, fee 10 bps; 990 rows in `sweep1.csv`) -> `build_groups.py` (neighbourhood-averaged long/short vote per indicator x TF, `groups.pkl`) -> `an*.py` ensemble / overlay tests (1h-grid lab, `lab.py`) -> official engine (`t_primary.py`, `t_var*.py`, `validate_entry.py`).
Exploration used 2020-2022; 2023 was used as a check and for the final lab-vs-engine comparison only. Selection filter (on 2020-22 only): group long-only Calmar > 2, 2022 > -45%, 2020 > +50%, not 1h -> 39 groups; two 1h groups dropped for cost, 37 kept.

## Findings
- Long-only trend/breakout indicators on 1D and 4h are positive in 92-94% of cells in 2020-22 and 98-100% in 2023. Same rules long+short: median 1D cell Calmar 0.34, 4h 0.16, 1h negative. The pure short leg of the ensemble lost money in 2020, 2021, 2023 and made +41% in 2022.
- Best families: Keltner breakout, Ichimoku, Bollinger breakout, SMA filter, Aroon, AO, MACD, CCI, ROC momentum, SuperTrend, Squeeze, WaveTrend (1D).
- Failed: all 1h variants (cost), Connors RSI (tiny exposure, 2023 negative), RSI/StochRSI/Williams/BB/MFI mean-reversion, STC/Coppock/QQE/TRIX/KST/Fisher/OBV long-short (large DD in 2022; the long-only versions are OK but missed the A filter).
- Overlays tested: inverse-vol per coin (kept; balances years, dev Calmar 3.0 -> 3.6, 2023 2.8 -> 3.5), portfolio vol target (no gain), BTC-regime gate for shorts (no gain), short consensus threshold (no gain), conviction power on votes (A up, 2023 down, dev flat), equity-curve rules (not tried, path risk).
- Lab (frictionless re-weighting each hour, no funding) overstates long-only: engine funding drag on a long book is large; k=0 long-only engine Calmar 1.75 (lab 2.8) -> not submitted. k = 0.5-0.75 shorts earn funding, engine Calmar 2.9-3.0.
- Band hold thr: 0 -> Calmar 2.47 (5.8 tr/wk), 0.015 -> 3.11, 0.02 -> 2.82, 0.03 -> 2.91, 0.05 -> 2.71. Kept 0.03 (first value tried). REBALANCE "1D" gave 2.70 vs 2.91 (kept None).
- A cosmetic warning (divide by zero in CCI when mean deviation is 0) is harmless: the signal is NaN there and the state holds.
