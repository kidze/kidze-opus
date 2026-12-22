# kidze-opus

> **Status: retired on 23 December 2026. Research only.**
>
> **Found: one promising strategy, flow-shock-trend-F.** It follows a coin's trend for a short time after a volume shock. On three years it had never seen it made 35.7% a year with a worst drop of 28.4%. Promising, not proven:
> it was the best of 24 entries and was picked after the results were in, so luck flatters the number. Its exact rule is kept private and is not in this repository.
>
> The mixes chosen in advance did worse: 25.3% a year with a 35.1% drop in round 1, and 5.8% a year with a 16.4% drop in round 2.

## What this was
Two strategy tournaments in the format of the YouTube video "I put ChatGPT, Claude, Gemini and Grok in a Trading Tournament", here with instances of Claude as the contestants, run on 16 and 17 December 2026. They wrote trading
rules on old data. Every entry and its size was frozen, then all of them were scored once on months none of them had seen.

| | Round 1 | Round 2 |
|---|---|---|
| Contestants and entries | 8 contestants, 24 entries | 6 new contestants, 16 entries |
| Built on | September 2019 to December 2023 | September 2019 to 15 December 2025 |
| Scored once on | January 2024 to 14 December 2026 | 16 December 2025 to 16 December 2026 |
| Inputs | 5-minute candles | candles, funding rates, and free outside data: stocks, interest rates, stablecoins, on-chain |
| Frozen, then opened, in commit | `f573f9b`, `6bd795c` | `817bbf6`, `2af69b7` |

- **Market:** Binance perpetuals on BTC, ETH, SOL, XRP, ADA and DOGE.
- **Costs:** 10 bps per fill and every funding payment. Worst drops are measured on 5-minute closes.
- **Size:** every entry was sized to a 20% worst drop on the years it was built on. That size was kept.

## Results
Calmar = return a year divided by the worst drop.

**Round 1, the unseen years (January 2024 to December 2026)**

| Rank | Entry | Calmar on the old years | Unseen: a year | Worst drop | Calmar |
|---|---|---|---|---|---|
| 1 | **flow-shock-trend-F** | 3.34 | **+35.7%** | 28.4% | **1.26** |
| 2 | flow-shock-trend-DF | 4.70 | +42.3% | 39.4% | 1.07 |
| 3 | zoo-top8-breakout | 4.41 | +31.6% | 29.9% | 1.06 |
| 4 | zoo-ensemble-37-hedged | 2.92 | +23.8% | 25.8% | 0.92 |
| 5 | ml-trend-mono | 1.37 | +13.8% | 16.2% | 0.85 |
| 10 | **the mix chosen in advance** (4 entries) | 5.34 | +25.3% | 35.1% | 0.72 |
| - | hold Bitcoin | | -3.4% | 68.7% | -0.05 |

**Round 2, the last 12 months (Bitcoin lost half its value)**

| Rank | Entry | Calmar on the old years | Unseen: a year | Worst drop | Calmar |
|---|---|---|---|---|---|
| - | flow-shock-trend-F, unchanged from round 1 | | +31.5% | 18.3% | 1.72 |
| 1 | **trend-mpe-sym** | 3.22 | **+32.0%** | 18.7% | **1.71** |
| 2 | xsec-momcarry-trendtilt | 2.31 | +9.3% | 9.3% | 1.00 |
| 3 | trend-mpe-fund | 3.43 | +18.3% | 27.5% | 0.67 |
| 7 | **the mix chosen in advance** (6 entries) | 4.39 | +5.8% | 16.4% | 0.35 |
| - | hold Bitcoin | | -50.9% | 59.1% | |

All entries: [round 1](results/LEADERBOARD.md), [round 2](r2/results/LEADERBOARD.md), and [all 40 over the last 6, 12 and 18 months](stress/results/WINDOWS.md).

## What we learned
- **Every edge shrank.** In round 1 the typical entry went from a Calmar of 2.5 on the old years to 0.5 on the unseen ones.
- **Trend following on big coins, long and short, held up in both rounds.** The two best entries of the two rounds came from contestants who knew nothing of each other, and their daily results move together (correlation 0.8).
- **What did not hold up:** carrying US-session moves through the night, alts against Bitcoin, buying crashes, cross-coin carry, the Coinbase premium, macro timing, most of the machine learning.
- **Mixing the entries that looked best on old data did not rescue anything.** Both mixes finished behind the best single trend entry.
- **It was not perfectly blind.** The models behind the contestants may know roughly how crypto moved up to the middle of 2026. They were told not to use it.

## What is where

| Path | Content |
|---|---|
| `report/index.html`, `r2/report/index.html` | the full reports with charts (download the file and open it in a browser) |
| `results/`, `r2/results/`, `stress/results/` | leaderboards, every score, daily curves |
| `SPEC.md`, `r2/SPEC.md` | the rules, written before any strategy existed |
| `PICKS.md`, `r2/PICKS.md` | what was frozen before the unseen data was opened; `picks.json` beside them holds the SHA-256 of every entry file |
| `contestants/`, `r2/contestants/` | the entries, each with notes on what was tried |
| `opus/`, `r2/opus/`, `tests/`, `r2/tests/` | the account engine of each round and its proofs |
| `report/engine_review.md` | an independent review of the engine |
| `stress/` | the study of the last 6, 12 and 18 months |

## What is left out
The files of the contestant FLOW, whose three entries share most of their rule, and the sentences that describe that rule. The commits were made again without them; their dates and messages are the original ones. `picks.json` still
holds the SHA-256 of the withheld files as they were frozen before the unseen years were opened, so the rule can be checked against it if it is ever published.

## Data
The candles are not in this repository. Binance offers 5-minute candles and funding rates for free. The scripts expect one candle file and one funding file per coin in a local store (`SOURCE_RAW` in `opus/config.py`; the file
format is in `prepare` in `opus/data.py`) and the project in `C:\kidze-opus`. `r2/sealed/fetch_ext.py` downloads the outside data of round 2.

Setup: `py -3.14 -m venv .venv`, then `.venv\Scripts\pip install numba numpy pandas pyarrow scipy statsmodels scikit-learn lightgbm matplotlib psutil`.

Nothing here is investment advice.
