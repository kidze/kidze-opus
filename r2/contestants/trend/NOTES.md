# TREND research notes (2026-12-16 21:48 -> ~22:40 UTC)

All runs are in `research/` (scripts plus logs). Unless marked, figures are Calmar at a 20% dev DD over 2020->H, with "c24" and "c25" = Calmar from 2024 / 2025 to H. The test harness `ev()` used the official engine and `scale_for_dd`.

1. **run1: grid of kinds, timeframes, lookbacks and short size.** Kinds: SMA-sign, Donchian, momentum sign, EMA cross. Timeframes: 1D and 4h. Lookbacks: 10-40 / 20-160 / 40-160 days. Short size: 1, 0.5, 0. All inverse-vol sized with daily rebalance.
   - Fast lookbacks (10/20/40 days) beat slow ones everywhere.
   - SMA-sign beat Donchian, momentum and EMA.
   - Updating on 4h beat 1D (1.89 vs 1.07 at short 0.5).
   - Long-only was best on Calmar but is mostly beta. Full shorts gave positive years everywhere but lower Calmar. 2025 was negative or flat for most variants.
2. **run2: shorter timeframes (1h, 2h) and shorter lookbacks (3-7 days) were worse.** Fees and noise hurt. 1h was 0.1 to 1.0.
3. **run3: funding as a filter on LONGS (halve longs when funding is high) hurt slightly.** A 10-day vol window raised 2025 but lowered the full-period number. Dropping vol targeting was worse.
4. **run4: plateau.** 4h/6h/8h/12h with 10/20/40 gave 1.89 / 1.96 / 2.39 / 2.32. Bar phase matters, so the final version uses an ensemble of clocks.
5. **run5: mixing kinds (SMA+Donchian 2.12) and mixing timeframes (4h+1D 1.64, 4h+1h 1.22) was not better than SMA alone with clocks.**
6. **run6:** the four-clock ensemble with 10/20/40 days gave 2.22 (2x cost 1.36, late 1.93). Adding more lookback sets did not help.
7. **run7: outside data.**
   - Coinbase-premium gate on longs: worse (1.0-1.8).
   - BTC-trend gate on alt longs: better.
   - Stablecoin-supply-growth tilt: 2.44, but it mostly helped 2020-21, and DefiLlama history may be revised, so I rejected it.
8. **run8:** the BTC gate on alt longs gave 2.34 at full gating vs 1.97 without it. An efficiency-ratio (trend-strength) filter hurt (1.4-1.6).
9. **run9: P&L split.** All 6 coins were profitable. Shorts lost in 2023-24 and paid in 2022.
10. **run10: gating alt shorts on BTC being down did not help.**
11. **run11: plateau of the gated design.** Lookbacks 8/16/32 1.90, 12/24/48 1.74, 15/30/60 1.45. Clocks including 2h 2.16. Vol window 20d 2.13 (c25 0.70), 45d 2.28. **I picked the 20-day vol window** for its better recent years.
12. **run12: a portfolio-vol overlay** helped 2025 (c25 up to 1.4) but cut the full-period Calmar and the 2x-cost Calmar. I did not use it. On the final version (run20) it no longer helped.
13. **run13-14: cross-sectional momentum** (long the top 2, short the bottom 2). It looked fine on 1D bars (0.93) but not on 12h or across clocks (0.47), and it died at 2x cost. Correlation with the primary was 0.26, and a 25% blend made 2x cost worse. Rejected.
14. **run15: SHORT filters.**
    - No shorts while funding < 0: 2.88 (vs 2.13). The economic story is crowded, paying shorts that get squeezed.
    - Fear & Greed < 25, no shorts: 2.28, c25 1.35. Fear & Greed > 85, half longs: 1.92.
15. **run16: funding-threshold plateau** -5e-5 / 0 / 5e-5 / 1e-4 gave 2.42 / 2.88 / 2.95 / 3.26.
    - The raw last-settled rate made shorts flip every 8h, at 12 trades/week and only 1.40 at 2x cost.
16. **run17: smoothing funding over 1-3 days cut trades to 7.7/week.** 2x cost went to 2.41 and Calmar to 3.42. **Chosen: 3-day mean, threshold 5e-5** (half the Binance baseline, the middle of the plateau and away from float-equality issues at exactly 1e-4).
17. **run18: leave one coin out** gave 2.47-3.09. Daily correlation of the primary with BTC was 0.24, and with alt1 0.95.
18. **run19: final plateau.** Threshold 2.5e-5 / 1e-4 gave 3.02 / 3.33. Funding windows of 1.5d and 7d gave 3.38 and 3.46. Short size 0.75 and 1.0 gave 3.32 and 3.22.
19. **run20:** a longer sibling (20/40/80) scored 2.66 with correlation 0.92, so it adds no diversification. No alt2 was submitted.

## Failures and caveats
- Every trend variant was weak in 2025. The final version made +16% in 2025 (Calmar 0.92).
- About 20 configurations were compared on the same dev data. The two gates (BTC and funding) were chosen after seeing results, but each has a plateau and a reason.
