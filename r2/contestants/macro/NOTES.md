# MACRO research notes (what I tried, failures included)

Tools: research/prep.py (daily panel from load_dev), research/lib.py (fast daily simulator: weight at day close, next-day return,
10 bps on turnover, funding, sized to 20% DD), research/t*.py sweeps, research/e1.py + dd.py (real engine), research/corr.py.
All numbers below are daily-simulator, official 20%-DD size, 2020-01-01 -> H unless marked "engine".

## Baselines
- Equal-weight buy-and-hold: Calmar 0.78. Per-coin trend long/flat SMA20/50/100/200: 1.05 / 1.42 / 0.67 / 1.01 (recent 0.3-0.75).
- Trend long/short SMA50: 0.84; SMA100: 0.19. Shorting crypto trend is weak.

## Single outside-data filters on trend (SMA50) - t2.py
Helpful and sensible: Nasdaq > MA50/MA20 (2.28/2.24, recent ~1.1-1.2), SPX > MA20 (1.90/1.30), VIX < MA10/20/50 (recent 1.8-1.95),
stablecoin supply 60/90-day growth > 0 (2.1/2.0), BTC MVRV > MA200 (2.32), real yield < MA20 (2.65 but recent 0.33: dropped as unstable).
Weak or useless: US 10y trend, curve steepening, broad dollar trend (recent negative), WTI, MVRV absolute bands (<2/2.5/3),
Fear & Greed thresholds (fng>20/30 ~1.3-1.4; fng<70/80 hurts), Coinbase premium 7/14/30-day sign (1.2-1.3, recent mixed),
ETH premium (weak), active addresses (mixed).

## Composite (t3-t5, t9, t11)
- 4 votes (NDX>MA50, VIX<MA20, stable 60d growth, MVRV>MA200) x trend: Calmar 2.3-2.6, recent 1.2-1.4.
- Adding a 5th vote (premium, F&G, SPX, active addresses, real yield) did not improve both full and recent; kept 4.
- Score power: linear 2.33, ^1.5 2.89, ^2 2.72-2.80, ^3 2.3-2.4 -> squared (economically: act when most channels agree).
- Inverse-vol vs equal weight: similar Calmar, IV better recent; vol sampled weekly cuts churn.
- Threshold (score >= 0.5) worse than proportional.

## Things that failed
- Short sleeves in risk-off (shorts when trend down and score low/zero, 0.5x or 1x): always lower Calmar and recent (t4, t8).
- Funding crowding filter (halve/zero when 7d funding > 2/3/5 bps): neutral to worse (t7).
- BTC-trend gate/tilt for alts: no change (t13).
- Coinbase premium as an hourly signal (z-score vs 3-14 days, 1h-72h horizons): IC +0.03 to +0.1 in 2019-2024 but ~0 in 2025;
  as a strategy after 10 bps it is Calmar <= 1.3 with turnover 5-40/week, decaying (h1.py, h2.py). As a tilt on the primary: +0.2 Calmar
  but worse with a 1-day delay; not used.
- Contrarian panic buying (F&G <= 10-25, BTC 30d drawdown <= -20/-30%, VIX spike, MVRV < 1/1.2): Calmar <= 0.66 (t16).
- Ex-ante (covariance) vol targeting: no gain (1.3-1.9). REBALANCE None in the engine: Calmar 1.84 vs 2.52 with "1D" (drift concentrates winners).

## Book vol target (t13-t15) - the last big gain
k = 20% / book's own 30d realized vol, capped. Calmar 2.77 -> 3.3-3.8, recent 1.42 -> 2.6-3.9, 2025 -7% -> +10..+25%.
Holds for windows 20/30/60, caps 1.5/2/3, every weekday of a weekly update, and on the linear-score and majors-only versions.
Daily k with 14-day smoothing removes the weekday phase. Engine: cap 2 -> 3.01 / recent 3.11; cap 1.5 -> 3.16 / 3.30 (chosen; lower tail gross).
Why it helps: the official size is set by the worst dev drawdown, which comes from violent stretches (2021, 2022, Oct 2025);
targeting the book's realized vol cuts those and uses the calm ones. Caveat: it raises exposure right after flat/quiet periods.

## Engine checks
Primary passes validate_entry (look-ahead 32/32 ok, deterministic, 0.1-0.6 s per run). Worst drawdown troughs at official size:
2025-10-10 (-20%), 2022 (-19..-20%, a slow bear bleed), 2025-12-15 (-18%, still open at the end of dev).
Return correlations (daily): primary/alt1 0.86, primary/alt2 0.82, alt1/alt2 0.70, primary vs EW buy-and-hold 0.54.
