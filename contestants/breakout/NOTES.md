# NOTES (what I tried; 2020-2022 lab unless stated; Calmar at the official 20%-DD size)
Engine quirk used: a weight that does not change is held in contracts, so exposure drifts; REBALANCE="1D" re-sizes daily (cost small). Pyramiding (no rebalance) looked better in-sample (+0.3 Calmar) but it concentrates into the biggest winner; I kept "1D".

## Failures (kept out)
* **Opening-range breakout** (00:00 UTC and 09:30 New York DST-aware; range 30-240 min; hold 4-24 h; stop at far side or mid; vol-scaled): Calmar -0.3..0 everywhere, every year negative. Gross of costs it is ~+0.02-0.06 CAGR at tiny size: the edge is below the 20 bps round trip. Dead (this is the video's ChatGPT result).
* **Bollinger-inside-Keltner squeeze release** (1h/4h, TTM-style, momentum exit): Calmar ~0 (-0.2..+0.3). As an *entry filter* on Donchian (recent squeeze percentile <0.15/0.3): mixed (helps N120/180, hurts N30/60); dropped.
* **Impulse-bar continuation** (range > m x ATR, close in top/bottom quartile, hold H bars): event study looked good at 1-4 day horizons, but the strategy is peaky: 4h m=3 Calmar 2.2, m=2.5 0.6, m=3.5 1.0, q 0.9 0.6 -> a single cell; discarded as overfit. 1h versions lose after costs.
* Efficiency-ratio / trend-regime (SMA 50/100/200) filters: no gain.
* Volume-expansion filter: same as ATR expansion (4.3 vs 4.2), ATR&volume 4.5 - noise; dropped to keep it simple.
* Trailing ATR chandelier exits (k 3/5): no consistent gain over the opposite-channel exit.
* 8h/12h/1D Donchian ensembles: 1.3-2.0, and 1h/2h lower than 4h (time-equivalent filters: 1h 2.6, 2h 3.6, 4h 4.2, 8h 2.1, 12h 1.5). 4h kept; 2h/1h not added.
* Exit ratio: 0.25 -> 2.4, 0.5 -> 3.1, 0.75 -> 4.1, 1.0 -> 4.6 (single phase). Monotone in a bull-heavy sample = suspicious; averaged 0.5/0.75/1.0 instead of picking 1.0.
* Expansion-filter threshold is jumpy (10/60 thr 1.0 -> 3.05, 1.1 -> 1.7; 5/30 thr 1.1 -> 3.3); hence 4 variants averaged.
* 4h grid origin matters: offset 0 h 4.19, 1 h 2.93, 2 h 2.97, 3 h 2.59 -> phase averaging; the headline 4.2 was luck.

## What survived
Donchian + Keltner breakouts on 4h, expansion gate, daily vol sizing, portfolio vol cap, 4-phase average. See ENTRY.md.
2023 was looked at only through validate_entry scorecards after the design was fixed (and the tweaks since: phase averaging, Keltner half, are 2020-22-motivated).
Files: lib.py/core.py (research + engine of the entries), build_entries.py (writes the three entries from core.py), s*.py/c*.py/orb.py/sq.py/imp*.py/kel*.py/vol1.py/abl.py (experiments), evidence.py + ev_*.log (robustness runs).
