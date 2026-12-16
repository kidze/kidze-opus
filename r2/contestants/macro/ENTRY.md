# MACRO entries (round 2)

## Primary: `strategy_primary.py` (NAME `macro-riskon-trend`)
**Idea.** Hold crypto only when both the coin and the outside world are risk-on, and size the book to a steady risk level.
1. **Coin trend (per coin, daily close):** share of its 30/40/50/60-day means that the close is above (0, 1/4 ... 1).
2. **Macro risk-on score (whole book):** share of 4 votes, each a different channel:
   Nasdaq > its 50-day mean (equity risk appetite); VIX < its 20-day mean (falling implied vol);
   total USD stablecoin supply up over 60 days (crypto dollar liquidity); BTC MVRV > its 200-day mean (holders' profit rising).
   The score is **squared**, so the book is mostly invested when 3-4 votes agree (4/4 -> 1, 3/4 -> 0.56, 2/4 -> 0.25).
3. **Weights:** coin weight = trend x score^2 x inverse-volatility share (30-day vol, reset Mondays), sum <= 1. Long/flat, no shorts.
4. **Book vol target:** the whole book is multiplied by k = 20% / (the book's own 30-day realized vol), capped at 1.5, smoothed over 14 days.
   Calm stretches (and fresh entries after being flat) carry more exposure; stretches where the book itself has been volatile carry less.
`REBALANCE = "1D"`. All inputs daily, read through `bars.resample("1D")` / `d.ext` / `d.to_5m` only. Max target gross 1.5 (x official scale 1.03).

**Why it should keep working.** Crypto is a high-beta risk asset: it does well when global risk appetite and dollar liquidity are
expanding and badly when they contract. Trend is paid by slow-moving/late capital; the macro votes keep the book out of the trend
signals that fire while equities, vol and liquidity disagree (bear-market rallies). Vol targeting is the standard way to keep risk
steady across regimes; it matters here because the official size is fixed by the worst dev drawdown, so a calmer year gets used.
No parameter was fitted to a level; every vote is "above/below its own moving average" with round lookbacks.

### Dev scorecard (validate_entry.py, official scale 1.029 -> dev max DD 20%)
| view | CAGR | max DD | Calmar |
|---|---|---|---|
| dev 2020-01-01 -> H | +63.3% | -20.0% | **3.16** |
| 2x cost | +60.0% | -20.9% | 2.86 |
| fills 5 min late | +62.1% | -19.9% | 3.13 |
| from 2022 | +39% | -20% | 1.93 |
| from 2023 | +56% | -20% | 2.79 |
| from 2024 (recent) | +66% | -20% | **3.30** |
| from 2025 | +16% | -20% | 0.81 |

Per year: 2020 +153%, 2021 +102%, 2022 -2%, 2023 +37%, 2024 +134%, 2025 +15% (5 of 6 up). 440 trades, 1.4/week, Sharpe 2.0,
long-only, in market ~3/4 of the time; daily-return correlation with an equal-weight buy-and-hold 0.54.

### Robustness evidence (research/ scripts; daily simulator cross-checked against the engine)
- Plateau without the vol target (score^2): trend sets 20-60 days x every macro lookback scaled 0.5x-2x -> Calmar 2.3-3.1, recent 1.2-2.0;
  only 60-100-day trends are weaker (1.5-1.9). Linear vs squared score: 2.3 vs 2.8 (powers 1.5-3 all >= linear).
- Leave-one-vote-out: Calmar 1.75-2.68, recent 1.02-1.54: no single input carries it. Macro-only (no coin trend) x buy-and-hold: Calmar 1.41.
- The macro filter improves trend-only on every coin (BTC 0.66->1.10, ETH 1.01->1.82, SOL 1.37->2.35, XRP 0.16->0.28, ADA 0.63->1.17, DOGE 0.97->1.40),
  and on subsets (BTC+ETH, XRP+ADA+DOGE).
- Vol target: window 20/30/60 days x cap 1.5/2/3 all raise recent Calmar (2.2-3.9 vs 1.4); every weekday phase of a weekly update helps;
  the daily-update + 14-day smoothing used here has no phase. Engine: cap 2 -> 3.01 / recent 3.11; cap 1.5 -> 3.16 / 3.30.
- Halves: 2020-22 and 2023-25 both clearly positive (from-2023 Calmar 2.79).

### Risks
- Long-only beta timing: a fast crash while all 4 votes are on (e.g. 2025-10-10: -7.7% in two days at gross 0.47) is not avoided; at full
  risk-on the gross is up to ~1.5. Dev ends in an 18% drawdown (Oct-Dec 2025), so the holdout starts mid-drawdown.
- Few independent macro regimes in six years; equity-crypto linkage could weaken. MVRV and stablecoin series may carry revisions (SPEC limit d).
- Funding is a real cost for a long book (about $175k over dev at official size vs $97k fees).

## Alternates
- `strategy_alt1.py` (`macro-riskon-trend-novt`): the primary without the book vol target. Dev official Calmar 2.52, recent 1.42, 2x cost 2.39, late 2.42; 2025 -6%. Correlation with primary 0.86.
- `strategy_alt2.py` (`macro-riskon-majors`): same rules on BTC + ETH only, equal weight, with the vol target. Calmar 2.11, recent 2.42, from-2025 1.99, 2x 1.93, late 2.04; 0.4 trades/week; 2025 +25%. Correlation with primary 0.82.
