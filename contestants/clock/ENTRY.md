# CLOCK - ENTRY (contestant "clock")

Files: `strategy_primary.py` = z-sized night continuation (NEW primary), `strategy_alt1.py` = previous binary primary (fallback), `strategy_alt2.py` = z-sized, all 6 coins (hedge).
`old/` holds the earlier binary 6-coin and strict variants (also validated). All use `_core.py`. All PASS `validate_entry.py` (strengthened checker).

**Update (round 2):** primary now sizes each trade by conviction, size = min(z, 2) where z = move / (30-day vol x sqrt(Lp)) >= 1, instead of size 1.
Why: gross edge per trade rises with z, so more notional goes where edge/cost is best. Results vs the binary book (2020-22 fit window, 1x): Calmar 3.41 vs 3.11;
at 2x cost 2.31 vs 1.72; ex-DOGE-squeeze 2.15 vs 1.82; return/maxDD by year 2020 3.0 vs 2.4, 2021 7.0 vs 4.9, 2022 2.2 vs 2.4. Plateau: cap 1.5-3.0 gives Calmar 3.3-3.4
and 2x 1.95-2.34; every parameter neighbour (A, thr, Lp set, entry window, hold 8/12h) keeps 2x Calmar 1.85-2.8. Tried and rejected: stops (0.5-2 sigma x sqrt(Ln); all lower Calmar,
signal is noisy and dips recover), trailing exits (1.5 sigma neutral, tighter worse), 1/z or 1/size (lower), size = |move| (worse tail dependence), a second component
(morning/afternoon/early-night momentum or fade books, BTC/ETH-only book, midnight reversal: none adds Calmar). Turnover check: entries+exits = 100% of traded notional, so no wasted churn to remove;
cost is 23% of gross P&L at 1x.

## Idea (primary: clock-night-continuation)
Trade the US-afternoon-to-Asian-night window on ADA, DOGE, XRP, SOL, Monday-Friday only. At each hourly close from 15:00 to 22:00 UTC
(8 staggered entries, each 1/8 of the book) a coin gets +1/-1 if its move over the last Lp hours (Lp = 8, 10, 12, 14; the four votes are averaged)
is both >= 4% x sqrt(Lp/12) in absolute terms and >= 1.0 sigma of the coin's own trailing 30-day hourly vol. The position is held for 10 hours
(the Asian night; exits land 02:00-09:00 UTC) and each coin carries 1/4 of the book.
Self-pause (the video's rule, causal): the book is switched off while its own trailing 365-day paper P&L (net of 10 bps/fill on the paper turnover) is negative.

## Why it should last
A move that already ran through the London and US sessions is carried into the thin Asian hours by retail alt flow, leveraged-long/short chasing and
liquidation cascades; nobody has to arb it away in the 10h window and the move is large relative to 20 bps round-trip cost. It lives in the alts
(retail/thin books) and not in BTC/ETH (net edge about zero after cost). Weekends are skipped: no US-equity flow to carry (weekday entries beat
weekend entries in 2 of 3 dev years, and the filter lifts dev Calmar 2.6 -> 3.4 on the 2020-22 fit window).

## Parameters (7 numbers, all on a plateau)
Es = 15..22 UTC, Lp = {8,10,12,14}h, A = 4%, thr = 1.0 sigma (30-day), hold 10h, coins 4 alts, weekdays Mon-Fri, pause window 365d.
Official size constant on dev = 1.49 (set by the validator).

## Dev scorecard (validator)
| | CAGR | maxDD | Calmar | trades/wk |
|---|---|---|---|---|
| NEW primary z-sized, official size (x0.762) | 48.4% | -20.0% | 2.42 | 10.1 |
| NEW primary, 2x cost, official size | 33.7% | -22.5% | 1.50 | 10.1 |
| NEW primary, fills 5 min late, official size | 47.8% | -19.4% | 2.46 | 10.1 |
| alt1 binary (old primary), official size | 49.6% | -20.0% | 2.48 | 10.0 |
| alt1 binary, 2x cost | 32.0% | -25.6% | 1.25 | 10.0 |
Per year (official size) new primary: 2020 +46%, 2021 +112%, 2022 +42%, 2023 +10% (binary: +45/+111/+51/+9).
alt2 (z-sized, 6 coins): official 32.3% / -20.0% / 1.62 (2x: 0.96). Old 6-coin binary: 1.64 (2x 0.84); old strict (A=5%, thr 1.25): 2.24 (2x 1.61, 7.2 trades/wk).
Note: on the full dev window (incl. 2023) the 1x official Calmar is a tie (2.42 vs 2.48); the gain is at 2x cost, ex-squeeze (1.69 vs 1.43) and in 2020-22.

## Robustness evidence (final_checks.py, 1x, dev 2020-23 as submitted size)
- Fit on 2020-22 (Calmar 3.11). 2023 (+6% at 1x, Calmar 0.5) was looked at about a dozen times as diagnostics; the absolute-size filter was motivated by 2023 weakness AND by 2020-22 year-to-year stability, so 2023 is only a semi-clean check.
- Parameter neighbours (A 3-5%, thr .75-1.25, hold 8/12h, Lp sets): Calmar 2.0-2.4, all years but 2023 within +-8%.
- Leave-one-coin-out: Calmar 1.25 (no DOGE) to 2.42 (no XRP); every 3-coin book is positive in 2020, 2021, 2022.
- Clock placebo: shifting all entry hours by +6h..+18h kills it (Calmar -0.16..0.39); -1h/-2h/+1h/+2h degrade smoothly. The edge is tied to the 15-22 UTC window.
- Excluding the 3-week Jan-Feb 2021 DOGE squeeze: Calmar 1.43 (2021 +26%).
- DST: the same gross edge in US-summer and US-winter, so it is not an equity-clock artefact.

## Risks
1. Edge is regime/size dependent and decayed after the 2020-21 mania (gross per trade ~150 bps in 2020-21, ~80 in 2022, ~25 in 2023 for the old z-only trigger).
2. Top 10 days produce about 3/4 of dev log-return; one DOGE squeeze is a big part of the 2021 number.
3. Cost sensitive: 10 trades/week at 20 bps round-trip; 2x cost halves Calmar.
4. Alt-only: if retail momentum in alts is gone in 2024-26 the book earns nothing (pause rule only reacts after a year).
5. Fits 2020-22 by construction; real out-of-sample check is the 2023 chop (+9% official size) and the holdout.
