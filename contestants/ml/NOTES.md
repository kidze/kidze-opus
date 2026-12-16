# NOTES: what I tried (including failures)

Process: lab 2020-2022, 2023 looked at repeatedly (so not clean). All numbers are dev, official 20% DD size unless said.

1. Pooled ML on 4h features for ALL features (44 features, ridge and LightGBM), target = forward vol-scaled return at 1d/3d/7d/14d.
   Out-of-sample rank IC flips sign by year (ridge 7d: +0.08, +0.04, -0.13, +0.06; LGBM about 0). P&L ~0 or negative. Dead.
2. Short-horizon (1d) reversal of the market return: univariate IC about -0.05 in all years, but a round trip costs 20 bps and
   the daily edge is about 20 bps: net negative after cost (Calmar < 0.8 best case, negative mostly).
3. Cross-sectional (dollar-neutral) ranking, rank target: strong rank IC 0.08-0.2 in every year, but the P&L was negative
   (2021 -15%): rank IC ignores size; short high-vol alts lost in the 2021 alt rally. Inverse-vol, vol-scaled demeaned target: also ~0. Dead.
4. Plain trend baselines (vol-scaled tanh of 3d-60d returns, long/short): Calmar 0.2-0.6; long-only versions 0.8-1.3. The short
   leg lost in every year including 2022 (-9%), so every final entry is long-or-flat.
5. LightGBM with monotone-increasing constraints on 8 trend features: Calmar about 1.0-1.6 lab (the ML finds a regularised trend). Adding free
   features (vol level, BTC state, cross-section) destroyed it (Calmar ~0): they only add fitting noise. Adding the two
   volume/vol-expansion features (volratio 3d/30d, volume z 30d) with monotone +1 helped (lab 1.5 -> 1.9).
6. Variants: ridge with positive coefficients 0.75; LightGBM classifier on sign 0.9; centring target on the training drift
   ~same; portfolio-vol overlay no consistent gain; EMA smoothing of the score no gain; monthly/6-monthly refits ~same.
7. Non-ML baselines in the same pipeline: single feature tanh (ret42 1.18, ret84 1.17, ret180 1.26, dma180 1.34); equal-weight
   z-composite of the 10 features 1.96 (expanding std, causal). Composite beat the fitted ML; blend 50/50 gives 1.92-1.95.
8. A subtle trap I avoided: normalising predictions by the global std of the OOS predictions is a (scale) look-ahead; the final
   code uses fixed constants and expanding statistics. Also decisions are sampled on calendar bar numbers, not array positions,
   so cut data gives identical weights.
9. Sensitivity noted: changing the weight rounding step 0.02 -> 0.01 moved the pure ML's Calmar 1.52 -> 1.37; differences below
   about 0.2 Calmar are noise.
10. Rank IC, weights and runs live in scratch/ (research scripts, not part of the entries).
