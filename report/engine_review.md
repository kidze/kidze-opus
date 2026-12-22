# Independent review of the kidze-opus engine (2026-12-17)

Method: step 1 wrote my own simulator (`my_sim.py`) from SPEC.md plus the engine/data docstrings only, then compared it with `opus.engine._simulate`. Step 2 read the code and tested each point with scripts in this folder (`cmp.py`, `cmp2.py`, `t_*.py`).

Slip to disclose: while printing the docstring I also saw the first ~35 lines of `_simulate` (signature and the start of the buffer-size loop). I saw none of the accounting body before my simulator was written.

## Verdict

**No money-formula bug found.** Short P&L, funding sign, fees on both sides, marked 5m NAV (start capital in the drawdown), CAGR years, per-year returns, episode accounting and profit factor all reproduce independently. The data cut is clean and the HTF mapping never shows an unfinished candle.

There are four RISKs, the most serious in the look-ahead checker. They do not change a number today, but they decide whether "proof 3" can be trusted.

## Findings, most severe first

### RISK-1: the look-ahead checker misses sparse one-bar leaks and any leak that bypasses `bars`
Evidence (`t_look2.py`, `t_look3.py`):
- The check only compares rows <= the cut, so a one-bar peek is visible only on the cut row itself. Leaks that fire on a few percent of rows are mostly missed.
- Strategy `rare_leak`: a new 2-day-high event, entered only if `close.shift(-1) > close`, held 12 bars. It is active on 13% of rows and uses the future. Defaults (n_cuts=6, 10 seeds): **9 of 10 seeds PASS**. With n_cuts=40, seed 0: **PASS (missed)**.
- Dense leaks are caught reliably. `peek1`, `centered rolling`, `unfinished day/hour (label-left ffill)`, `weights returned on the HTF index`, `full-sample z-score`, `full-sample median`, and `full-sample 99.5% quantile` all FAIL on 3/3 seeds.
- Bypass 1: a strategy that ignores `bars` and reads `data/dev/btc.parquet` itself, then peeks `shift(-1)`. **PASSES.**
- Bypass 2: a module-level cache computed on the first (full-data) call. **PASSES.**
- The CONTESTANT_GUIDE forbids reading other files, but nothing enforces it. `data/dev/*.parquet` and `funding_*.parquet` are on disk. Proof 6 (dev weights recomputed with the holdout present) does not catch a leak that sits inside dev.
- Fix: for the final entries run many more cuts, at least 300, and choose cuts at event rows, e.g. rows where the weight changes. Also compare the weights themselves under a per-row shift test (`bars` with the last k rows removed, for each row of a random sample). Statically scan entries for `read_parquet`, `open(`, `DEV_DIR`, `data/` and module-level caches, or run the check in a process that cannot read `data/`.

### RISK-2: no liquidation or intrabar model, and "5x cap" is a target cap only
Evidence (`t_gross.py`, `t_intrabar2.py`):
- Gross is capped on targets at fills. With an unchanged weight the contracts are held, so leverage drifts up as you lose. A 5x long with price 100 -> 82 gives NAV 9,500 and gross/NAV 43x. The engine only flags death when NAV <= 0 at a 5-minute close.
- Drawdown is measured on closes only. A static 5x BTC long loses 52% close-to-close in the worst 5m bar and 88% at the bar's low. A 5x BTC short on 2021-07-26 01:00 sees high 48,168 against previous close 36,736, i.e. +31% x 5 = NAV < 0 (this wick looks like a bad print, see NOTE-2).
- An equal-weight 5x long basket loses 79.7% close-to-close and 91.9% adverse-low in the worst 5m bar (2021-05-19 12:50).
- The "official 20% dev drawdown" is therefore a close-mark drawdown. Real liquidation (Binance maintenance margin) would trigger on wicks the engine ignores.
- Not a code error, but the tournament Calmar can flatter leveraged entries. Consider an intrabar adverse-low mark (worst bar low/high) for DD, or at least report `max_gross_seen` and worst intrabar DD next to every entry.

### RISK-3: official scale is frozen but the gross cap can bind differently on the holdout
`scale_for_dd` multiplies weights, then the engine clips by `max_gross` per close. `hi = max_gross/max_gross_dev` only guarantees the cap is not hit on dev. A holdout with more coins listed, or different weight spikes, can trigger silent scale-down. Counters already exist (`capped_closes`), so I suggest reporting them on the holdout board.

### RISK-4: bisection in `scale_for_dd` assumes DD is monotone in scale
It returns the first scale with |DD + 20%| < 2e-4, not the largest scale with DD <= 20%. I sampled DD(scale) for a MA strategy: monotone, then -100% (blown) at large scale. Non-monotone cases (fees dominate at tiny scale, or compounding wins) are possible but unlikely. Low severity. I also saw that for a strategy that loses money, the official size is tiny (0.0073x weights gives DD 20% with -5.4%/yr), which is harmless.

### NOTE-1: engine timing semantics the docstring leaves implicit (all consistent with my reading)
- Rule 8 says the account is "marked at the close", but the stored NAV at bar k is **post-trade** (the fee for a fill at that close is already in it). `tests/test_engine.py` case E confirms this. My first version marked pre-trade and differed by exactly the fee.
- No trade is simulated at the last bar k1, so the final NAV carries no fee for a decision at the last close. Consistent with rule 8; the docstring could say so.
- A settlement exactly at a 5m boundary is charged on the position held **over the previous bar**, i.e. before the fill at that close. A fill at the close pays nothing for a settlement at that same instant, and an exit at that close pays. That matches how the exchange behaves for a fill stamped just after the settlement time.

### NOTE-2: data oddities (close-based engine is unaffected, but strategies see them)
Unadjusted wicks in high/low: BTC 2021-07-26 01:00 high 48,168 (open 36,736, close 38,926); ETH 2020-03-13 02:35 high 323 (open 103); ADA 2020-02-28 low 0.0229 (open 0.0481). Some are real (2021-05-19), some look like bad ticks. Strategies using high/low (ATR, Donchian) can be hit. Data checks otherwise clean: no high<low, no close outside range, no non-positive prices, no duplicates, monotone timestamps, no NaN rows. BTC has no gaps; gaps exist for ETH/ADA/XRP/SOL/DOGE (valid shares 0.78-0.95 include pre-listing).

### NOTE-3: `_funding_matrix` rounds settlements to the nearest minute (latent, no effect on this data)
A settlement 1 to 30 s after a 5m boundary (e.g. 08:00:20) is charged on the *previous* bar (tested in `t_fmap.py`); 08:00:31 and 08:05:20 map correctly. Real settlements all lie within 0.047 s of the hour (checked for all 6 coins, 0 offsets > 1 s), so there is zero effect. Settlements mapped to bars before a coin's listing (ADA 36, DOGE 1, XRP 1) hit q=0 and are harmlessly ignored. The mapping has no unit test (the tests inject `funding_matrix`).

### NOTE-4: dev funding file contains one settlement at exactly 2024-01-01 00:00:00
It is charged on the 2023-12-31 23:55 bar, so it is a legitimate dev settlement, and funding is not given to strategies. The funding parquet files are still readable on disk. The guide says not to use them as a signal; this is not enforced.

### NOTE-5: smaller points
- `per_year` for a partial last year (holdout 2026 ends 12-14) is a partial-year return labelled "2026"; `worst_month` and `best_month` include partial first and last months.
- A flip counts as one new episode (n_trades), two fills. `trades_per_week` is episodes per week, not fills.
- `align_weights` silently drops coins not in `bars.coins` and unknown columns (wrong-case names become flat).
- `validate_entry` reports problems but still backtests. `backtest()` called directly does not check for inf weights.
- Fees are a flat 10 bps with no spread/size impact; fill at the bar close price.

## Checks that found NO problem (evidence)

1. **Independent simulator** (`my_sim.py`, own cash/contract accounting) vs `_simulate`: 12,000 random cases (flips, resizes, missing bars, late listings, funding, gross cap 5.0/1.5, fee 0/10 bps, forced re-size) plus 2,000 blown-account cases (900 died) plus 300 high-churn cases (weights change every bar, 90% missing bars, buffer-overflow probe): 0 disagreements at rtol 1e-9. Only convention differences were the two in NOTE-1.
2. Hand tests in `tests/test_engine.py` all PASS and are right (short P&L sign, funding sign: long pays on positive rate, fee both sides).
3. **Metrics:** 6 random 40-day runs on real dev data with flips, funding and rebalance. My own episode accountant (average-cost, flip fee split) matches `_episodes` per episode to 1e-10, as do sum(P&L) = dNAV, profit factor and win rate. CAGR, max DD and Sharpe recomputed independently are identical. Years = (end - start)/365.25 d from the account open. Per-year returns multiply to the total (-0.19997 vs -0.19997). Start capital is in the DD (`nav.iloc[0]`).
4. **HTF:** `to_5m` for 1h/4h/1D matches the independently computed last-closed bar close, changes exactly on the row whose close is the HTF boundary, and 25 random head cuts each for 1h/4h/1D/168h give zero change in a derived 3-bar-change feature (`t_htf.py`). An unfinished candle cannot be seen through `to_5m`. The pitfall is skipping `to_5m`, which the checker catches (see RISK-1).
5. **Dev cut:** all six bars files end 2023-12-31 23:55 (<2024-01-01), `load_dev` asserts it, and the funding cut is `<= H + 60 s` (only the 00:00:00 settlement, NOTE-4). No later data is on disk in `data/`.
6. **Reference vs engine** in `tests/test_engine.py` pass; the reference is not truly independent in trade rules (same author) but the money formula differs and my third implementation agrees with both.
7. **Look-ahead checker** catches the dense leaks listed in RISK-1.
