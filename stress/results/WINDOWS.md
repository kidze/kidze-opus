# Stress study 1: latest 6 / 12 / 18 months, every frozen entry

T = 2026-12-17 16:10:00+00:00 (close of the newest 5m bar). Windows start: 6m 2026-06-17, 12m 2025-12-17, 18m 2025-06-17.
Each size is fixed on 2020-01-01 -> window start only (the constant that gave that max drawdown there); the account starts fresh at the window start. Costs 10 bps per fill + funding. Round-1 entries were built on data to 2023-12-31; round-2 entries on data to 2025-12-15, so their 18-month window overlaps 6 months of their design data (marked *).

## All entries at the middle size (20% drawdown before the window), ranked by their worst window

| # | entry | round | 6m return | 6m DD | 6m Calmar | 12m return | 12m DD | 12m Calmar | 18m return | 18m DD | 18m Calmar | worst Calmar | up in all 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | trend-mpe-sym (trend alt1) | R2 | +32% | -13% | 5.68 | +32% | -19% | 1.69 | +57% | -23% | 1.55* | 1.55 | yes |
| 2 | bo-donchian-expansion (breakout alt1) | R1 | +23% | -11% | 4.74 | +25% | -19% | 1.32 | +32% | -19% | 1.06 | 1.06 | yes |
| 3 | trend-breakout-sym (trend alt2) | R1 | +17% | -7% | 5.65 | +20% | -13% | 1.50 | +21% | -13% | 1.01 | 1.01 | yes |
| 4 | flow-shock-trend-F (flow alt2) | R1 | +27% | -10% | 5.99 | +21% | -13% | 1.63 | +27% | -17% | 1.01 | 1.01 | yes |
| 5 | xsec-momcarry-trendtilt (xsec alt1) | R2 | +11% | -3% | 6.95 | +9% | -9% | 0.99 | +22% | -9% | 1.54* | 0.99 | yes |
| 6 | zoo-ensemble-37-hedged (zoo alt2) | R1 | +16% | -12% | 2.74 | +25% | -25% | 1.03 | +36% | -25% | 0.91 | 0.91 | yes |
| 7 | zoo-top8-breakout (zoo alt1) | R1 | +16% | -11% | 3.14 | +20% | -20% | 0.99 | +31% | -26% | 0.76 | 0.76 | yes |
| 8 | trend-blend-ab (trend alt1) | R1 | +12% | -7% | 3.41 | +13% | -11% | 1.22 | +14% | -12% | 0.75 | 0.75 | yes |
| 9 | bo-expansion-blend (breakout primary) | R1 | +18% | -10% | 3.95 | +22% | -25% | 0.89 | +29% | -25% | 0.74 | 0.74 | yes |
| 10 | trend-mpe-fund (trend primary) | R2 | +20% | -11% | 4.10 | +18% | -27% | 0.66 | +40% | -33% | 0.76* | 0.66 | yes |
| 11 | trend-breakout-atr (trend primary) | R1 | +13% | -7% | 3.96 | +12% | -10% | 1.12 | +12% | -12% | 0.64 | 0.64 | yes |
| 12 | flow-shock-trend-DF (flow primary) | R1 | +15% | -8% | 4.12 | +15% | -9% | 1.56 | +15% | -15% | 0.64 | 0.64 | yes |
| 13 | zoo-ensemble-37 (zoo primary) | R1 | +10% | -11% | 1.93 | +12% | -18% | 0.67 | +19% | -25% | 0.49 | 0.49 | yes |
| 14 | macro-riskon-majors (macro alt2) | R2 | +4% | -8% | 0.90 | +4% | -8% | 0.54 | +11% | -17% | 0.45* | 0.45 | yes |
| 15 | bo-keltner-expansion (breakout alt2) | R1 | +12% | -8% | 3.11 | +13% | -27% | 0.50 | +19% | -30% | 0.42 | 0.42 | yes |
| 16 | ml-trend-mono (ml alt2) | R1 | +9% | -11% | 1.80 | +2% | -13% | 0.18 | +6% | -16% | 0.25 | 0.18 | yes |
| 17 | revert-flush-deep (revert alt2) | R1 | +1% | -3% | 0.43 | +5% | -3% | 1.40 | +11% | -51% FAIL | 0.14 | 0.14 | yes |
| 18 | macro-riskon-trend (macro primary) | R2 | +6% | -12% | 1.00 | +2% | -13% | 0.12 | +13% | -24% | 0.34* | 0.12 | yes |
| 19 | flow-shock-trend-D (flow alt1) | R1 | +3% | -6% | 1.08 | +8% | -6% | 1.25 | +3% | -16% | 0.11 | 0.11 | yes |
| 20 | revert-flush-fast (revert alt1) | R1 | -0% | -5% | -0.01 | +6% | -5% | 1.29 | +6% | -38% FAIL | 0.10 | -0.01 | no |
| 21 | revert-flush-bounce (revert primary) | R1 | +0% | -4% | 0.19 | +2% | -4% | 0.40 | -2% | -41% FAIL | -0.04 | -0.04 | no |
| 22 | macro-riskon-trend-novt (macro alt1) | R2 | +2% | -9% | 0.43 | -0% | -9% | -0.04 | +1% | -18% | 0.04* | -0.04 | no |
| 23 | xsec-momcarry-halves (xsec alt2) | R2 | +4% | -5% | 1.48 | -0% | -8% | -0.05 | +10% | -8% | 0.84* | -0.05 | no |
| 24 | xs-mom-carry-trend (carry alt1) | R2 | +8% | -5% | 3.34 | -1% | -15% | -0.10 | +3% | -16% | 0.13* | -0.10 | no |
| 25 | xsec-momcarry (xsec primary) | R2 | +2% | -5% | 0.68 | -1% | -6% | -0.11 | +8% | -7% | 0.81* | -0.11 | no |
| 26 | ml-blend (ml primary) | R1 | +10% | -13% | 1.51 | -3% | -21% | -0.12 | +3% | -26% | 0.08 | -0.12 | no |
| 27 | ml-zcomp (ml alt1) | R1 | +9% | -12% | 1.49 | -5% | -23% | -0.22 | +0% | -29% | 0.01 | -0.22 | no |
| 28 | clock-night-z (clock primary) | R1 | flat (no trades) | 0% | n/a | -3% | -11% | -0.23 | -13% | -38% FAIL | -0.23 | -0.23 | no |
| 29 | clock-night-binary (clock alt1) | R1 | flat (no trades) | 0% | n/a | -3% | -11% | -0.27 | -13% | -38% FAIL | -0.23 | -0.27 | no |
| 30 | clock-night-z-6coins (clock alt2) | R1 | flat (no trades) | 0% | n/a | -3% | -13% | -0.24 | -13% | -32% | -0.27 | -0.27 | no |
| 31 | adapt-trend-ml-ensemble-novt (adapt alt1) | R2 | +3% | -12% | 0.51 | -8% | -20% | -0.41 | +10% | -24% | 0.28* | -0.41 | no |
| 32 | adapt-trend-ml-ensemble (adapt primary) | R2 | +6% | -7% | 1.75 | -16% | -32% | -0.50 | +8% | -33% | 0.16* | -0.50 | no |
| 33 | cb-premium-flow (swing primary) | R2 | -7% | -26% | -0.54 | +11% | -26% | 0.41 | +16% | -26% | 0.40* | -0.54 | no |
| 34 | cb-premium-flow-patient (swing alt2) | R2 | -7% | -23% | -0.62 | +7% | -23% | 0.31 | +15% | -23% | 0.42* | -0.62 | no |
| 35 | cross-ratio-trend (cross primary) | R1 | -1% | -6% | -0.33 | -11% | -16% | -0.67 | -4% | -21% | -0.12 | -0.67 | no |
| 36 | cb-premium-flow-majors (swing alt1) | R2 | -11% | -30% | -0.70 | +8% | -30% | 0.28 | +10% | -30% | 0.21* | -0.70 | no |
| 37 | xs-mom-carry (carry primary) | R2 | -2% | -11% | -0.38 | -10% | -14% | -0.71 | -8% | -16% | -0.33* | -0.71 | no |
| 38 | xs-mom-carry-voltarget (carry alt2) | R2 | -3% | -17% | -0.32 | -19% | -26% | -0.72 | -18% | -29% | -0.43* | -0.72 | no |
| 39 | cross-ratio-plus-xsmom (cross alt2) | R1 | -4% | -9% | -0.79 | -13% | -17% | -0.75 | -6% | -23% | -0.17 | -0.79 | no |
| 40 | cross-ratio-trend-slow (cross alt1) | R1 | -7% | -9% | -1.42 | -15% | -18% | -0.83 | -11% | -24% | -0.33 | -1.42 | no |
| - | BTC buy & hold (benchmark, 1x) | - | -33% | -53% FAIL | -1.02 | -50% | -59% FAIL | -0.84 | -60% | -69% FAIL | -0.66 | - | - |
| - | Equal-weight basket (benchmark, 1x) | - | -31% | -56% FAIL | -0.93 | -58% | -67% FAIL | -0.86 | -65% | -79% FAIL | -0.64 | - | - |

## The size knob (15 / 20 / 25% drawdown before the window)

| window | size | median return | median max DD | entries up | entries failing -35% |
|---|---|---|---|---|---|
| 6m | 15% | +4% | -7% | 28 of 40 | 0 |
| 6m | 20% | +5% | -9% | 28 of 40 | 0 |
| 6m | 25% | +6% | -11% | 28 of 40 | 1 |
| 12m | 15% | +4% | -11% | 24 of 40 | 0 |
| 12m | 20% | +5% | -14% | 24 of 40 | 0 |
| 12m | 25% | +6% | -18% | 24 of 40 | 2 |
| 18m | 15% | +8% | -18% | 31 of 40 | 1 |
| 18m | 20% | +10% | -24% | 31 of 40 | 5 |
| 18m | 25% | +12% | -29% | 30 of 40 | 12 |

## Top 10: every window x size (return / max drawdown)

| entry | 6m 15% | 6m 20% | 6m 25% | 12m 15% | 12m 20% | 12m 25% | 18m 15% | 18m 20% | 18m 25% |
|---|---|---|---|---|---|---|---|---|---|
| trend-mpe-sym | +23% / -10% | +32% / -13% | +40% / -16% | +23% / -14% | +32% / -19% | +41% / -24% | +41% / -17% | +57% / -23% | +75% / -29% |
| bo-donchian-expansion | +17% / -8% | +23% / -11% | +30% / -14% | +18% / -14% | +25% / -19% | +32% / -24% | +23% / -14% | +32% / -19% | +40% / -24% |
| trend-breakout-sym | +12% / -5% | +17% / -7% | +22% / -8% | +14% / -10% | +20% / -13% | +25% / -17% | +15% / -10% | +21% / -13% | +26% / -17% |
| flow-shock-trend-F | +20% / -8% | +27% / -10% | +36% / -13% | +15% / -9% | +21% / -13% | +27% / -16% | +20% / -13% | +27% / -17% | +35% / -22% |
| xsec-momcarry-trendtilt | +8% / -2% | +11% / -3% | +15% / -4% | +7% / -7% | +9% / -9% | +12% / -12% | +16% / -7% | +22% / -9% | +30% / -12% |
| zoo-ensemble-37-hedged | +11% / -9% | +16% / -12% | +20% / -15% | +19% / -19% | +25% / -25% | +31% / -30% | +27% / -19% | +36% / -25% | +44% / -31% |
| zoo-top8-breakout | +11% / -8% | +16% / -11% | +20% / -13% | +15% / -15% | +20% / -20% | +25% / -25% | +23% / -20% | +31% / -26% | +39% / -33% |
| trend-blend-ab | +8% / -5% | +12% / -7% | +15% / -9% | +10% / -8% | +13% / -11% | +17% / -14% | +11% / -9% | +14% / -12% | +18% / -16% |
| bo-expansion-blend | +13% / -7% | +18% / -10% | +23% / -13% | +16% / -19% | +22% / -25% | +28% / -31% | +21% / -19% | +29% / -25% | +36% / -31% |
| trend-mpe-fund | +15% / -8% | +20% / -11% | +26% / -14% | +14% / -21% | +18% / -27% | +22% / -34% | +29% / -25% | +40% / -33% | +50% / -41% FAIL |

## Checks

- Frozen code: every entry's files match the hashes recorded at its freeze: yes.
- Same weights as the round-2 unseal run on every shared bar (data to 2026-12-16 21:30): 40 of 40 entries.
