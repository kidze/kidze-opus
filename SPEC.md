# kidze-opus — tournament rules (fixed before any strategy is built)

Modelled on "I put ChatGPT, Claude, Gemini and Grok in a Trading Tournament" (Revelio Trading):
build on old years only, get scored once on years never seen.

| Item | Rule |
|---|---|
| Market data | Binance USDT-M perpetual 5-minute candles (open, high, low, close, volume) for BTC, ETH, SOL, XRP, ADA, DOGE, copied from the kidze-td store. Nothing else is a signal. |
| Free indicators | Anything computed from those candles, including downloaded open-source indicator code. |
| Dev data (contestants) | Every bar opening before **2024-01-01 00:00 UTC** (BTC from 2019-09-08). |
| Holdout (sealed) | **2024-01-01 00:00 UTC → 2026-12-14 19:50 UTC** (T = last 5m close in the store). Not on disk in this repo until the picks are frozen. |
| Account | One $100,000 account, marked on every 5-minute close. Dev score window 2020-01-01 → 2024-01-01; the holdout account starts fresh at 2024-01-01. |
| Timing | A weight is decided at a bar's close and filled at that close. Missing bars cannot trade. |
| Costs | 10 bps of traded notional on every fill + every Binance funding settlement on the position held (funding is cost only, never a signal). Stress: 20 bps per fill, and fills 5 minutes late. |
| Leverage | Sum of absolute weights capped at 5x. |
| Official size | Each entry is multiplied by one constant so its **dev** max drawdown is 20% (as the video sized every AI to the same training drawdown). The constant is frozen and reused on the holdout. |
| Ranking | **Holdout Calmar** (CAGR ÷ max drawdown, both on the marked 5-minute path). Also shown: CAGR, max drawdown, the owner's −35% gate, trades/week, per-year, dev Calmar. |
| Benchmarks | BTC buy-and-hold 1x and an equal-weight six-coin basket (both re-sized weekly, funding included). |
| Contestants | 8 agents (Sonnet, high effort), one strategy family each; one primary entry + up to two alternates each. Organizer: Opus (engine, proofs, portfolio). |
| Proofs before any number | (1) money formula by hand, (2) independent broker-style calculator on 300 random accounts, (3) look-ahead check on every entry: data cut / randomized / ×3 rally / ÷3 crash after random bars, weights up to the cut must not change, (4) determinism, (5) independent code review, (6) at the unseal, dev weights recomputed with the holdout present must equal the dev-only weights. |
| Freeze | Entries, official sizes and the organizer's portfolio are written to `PICKS.md` and pushed BEFORE the holdout data is copied in. The holdout is read once. No re-picking after it is opened. |

Honest limits: the agents (and I) know roughly how crypto moved after 2023 from training text, like the AIs in the video; they are told not to use it. One holdout of ~3 years is one path; the best of many entries on it is flattered by luck, so the portfolio is chosen on dev only and its holdout number is the one to trust.

## Organizer's portfolio rule (fixed 2026-12-17 ~02:00 local, before any entry was seen)
1. Candidates = every entry (primary or alternate) that passes my own re-run of `validate_entry.py`.
2. Keep a candidate only if, at official size on dev: Calmar >= 1.0; positive in at least 3 of 2020-2023;
   Calmar >= 0.5 at 2x cost; Calmar when filled 5 minutes late >= 70% of its normal dev Calmar; >= 20 trades.
3. Greedy by dev Calmar: take the next candidate unless its daily returns correlate > 0.7 with one already
   taken, or its contestant already has 2 sleeves. At most 6 sleeves.
4. Sleeves get equal starting budgets and are never rebalanced against each other; one constant k scales
   every sleeve so the fund's dev max drawdown is 20%. k is frozen for the holdout.
5. If nothing passes, the fund is the single primary entry with the best dev Calmar.
