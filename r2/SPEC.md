# kidze-opus ROUND 2: rules (fixed before any round-2 strategy is built)

Round 1 (repo root) stays frozen as it is. Round 2 runs the same kind of tournament again from scratch:
new contestants who never see round 1, newer data, more inputs, and a sharper aim, which is
**strategies that make money from today on**.

| Item | Rule |
|---|---|
| Data refresh | kidze-td's own scripts on 2026-12-17 04:31 local. **T = 2026-12-16 21:30 UTC** (close of the last closed 5m bar). Dates are counted from T. |
| Market data | Binance USDT-M perpetual 5-minute candles for BTC, ETH, SOL, XRP, ADA, DOGE (kidze-td store). |
| Funding | Binance funding rates are now an allowed SIGNAL (`bars.funding_rate`: last settled rate, usable 1 minute after settlement). Funding is still charged on every position. |
| Outside data | A free pack downloaded by the organizer, no API keys: S&P 500, Nasdaq, VIX, US 10y/2y yields, 10y breakeven, broad dollar index, WTI oil (FRED); Crypto Fear & Greed (alternative.me); total stablecoin supply (DefiLlama); Coinbase BTC-USD / ETH-USD hourly closes; BTC/ETH active addresses, transactions, MVRV, hash rate (Coin Metrics community). Every value carries a conservative "available at" time and enters the data only from then (`bars.ext`). Order books, liquidation prints and options data are out (the owner's standing rule). |
| Dev data (contestants) | Bars opening before **H = 2025-12-16 00:00 UTC** (T - 365 days, floored to the day) and side inputs known by H. |
| Holdout (sealed) | **2025-12-16 00:00 → 2026-12-16 21:30 UTC** (the last 12 months, the owner's standard holdout). Not on disk in r2 until the picks are frozen. |
| Account, timing, costs, leverage | As round 1: one $100,000 account marked every 5-minute close; decide and fill at a bar close; 10 bps per fill + funding; stress 20 bps and fills 5 minutes late; gross cap 5x. Dev score window 2020-01-01 → H. |
| Official size | One constant per entry so its dev max drawdown is 20%, frozen for the holdout. The report also shows other sizes (dev drawdown 15/25/30%) to pick a size against the -35% limit. |
| Ranking | **Holdout Calmar** at official size. Shown with it: CAGR, max drawdown, the owner's -35% gate (any 5-minute mark), trades/week, dev Calmar, recent-dev Calmar (2024-01-01 → H), and the months after 2026-07-01 (after the contestant models' knowledge cutoff). |
| Reference rows | BTC buy-and-hold, an equal-weight basket, and the 24 frozen round-1 entries scored on the same 12 months at their round-1 official sizes. |
| Contestants | 6 fresh agents (Opus, high effort), one family focus each, blind to round 1. One primary entry + up to two alternates each. Organizer: Opus (engine, proofs, data, portfolio). |
| Proofs | As round 1, plus side inputs: (1) money formula by hand, (2) second calculator on 300 random accounts, (3) look-ahead check per entry with bars AND funding AND outside data altered after each cut (cut / random / x3 / ÷3), (4) determinism, (5) planted-leak tests of the new inputs (r2/tests/test_r2_inputs.py), (6) at the unseal, dev weights recomputed with the holdout present must equal the dev-only weights exactly. |
| Freeze | Entries, sizes and the fund go into `r2/PICKS.md` / `r2/picks.json` and are pushed BEFORE the holdout data is copied in. The holdout is read once. |

Honest limits: (a) the contestant models' training knowledge runs to about mid-2026, so they may know roughly how
markets moved in the first half of the holdout; they are told not to use it, and the report shows the months after
2026-07-01 separately as the cleanest test. (b) The organizer has seen round 1's results (2024-01-01 → 2026-12-14);
the briefs carry none of it. (c) One year is one path; the best of many entries is flattered by luck, so the fund is
chosen on dev only and its number is the one to trust. (d) DefiLlama and Coin Metrics may have revised old values;
FRED equity and yield closes do not revise.

## Organizer's fund rule (fixed 2026-12-17 ~05:00 local, before any round-2 entry exists)
1. Candidates = every entry that passes my own re-run of `r2/scripts/validate_entry.py`.
2. Keep a candidate only if, at official size on dev: Calmar (2020-01-01 → H) >= 0.8; recent Calmar
   (2024-01-01 → H) >= 0.5; positive in at least 4 of the years 2020-2025; Calmar >= 0.5 at 2x cost;
   Calmar with fills 5 minutes late >= 70% of its normal Calmar; >= 20 trades.
3. Order by forward score = (dev Calmar + recent Calmar) / 2. Greedy: take the next candidate unless its
   daily returns correlate > 0.7 with a sleeve already taken, or its contestant already has 2 sleeves.
   At most 6 sleeves.
4. Equal starting budgets, never rebalanced; one constant k so the fund's dev max drawdown is 20%; k frozen.
5. If nothing passes: the single primary entry with the best forward score.
