# Round-2 contestant guide

You are one contestant in a crypto strategy tournament (rules: `C:\kidze-opus\r2\SPEC.md`). Your job:
build the strategy that will **make the most money, at the least pain, from today on**. You only get
data up to 2025-12-15; you are judged ONCE on the 12 months after that, which nobody shows you.

## Python
Always `C:\kidze-opus\.venv\Scripts\python.exe` (numpy, pandas 3, numba, scipy, statsmodels,
scikit-learn, lightgbm, matplotlib). First line of every script:
`import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus`
(lowers CPU priority, caps threads). Never put `C:\kidze-opus` itself on sys.path. Run from your own folder.

## Data and API
```python
from opus.data import load_dev
bars = load_dev()            # bars.open/high/low/close/volume/valid = DataFrames [5m open time x coin]
bars.funding_rate            # [5m x coin] last SETTLED Binance funding rate (per 8h settlement, e.g. 0.0001 = 0.01%)
bars.ext                     # [5m x series] free outside data, point-in-time (see the table below)
bars.coin("btc")             # one coin as a DataFrame
d = bars.resample("4h")      # complete 4h candles (also "15min", "1h", "1D", "168h" ...)
x = d.close["eth"].rolling(42).mean()
x5 = d.to_5m(x)              # back on the 5m grid, visible only after that 4h bar CLOSED
d.ext["vix"], d.funding_rate # side inputs as known at each HTF bar's close
from opus.engine import backtest
res = backtest(weights, bars, fee=0.001, rebalance=None)   # res.metrics() -> dict; res.nav
from opus.sizing import scale_for_dd                        # constant that gives a 20% dev drawdown
from opus.checks import lookahead_check                     # run it on every idea before trusting a number
```
- Index = bar OPEN time (UTC); a value at index t is known at t+5m (the bar close). Data: BTC from
  2019-09-08, the others from their listing; dev ends with the bar opening 2025-12-15 23:55.
- `weights` = DataFrame on `bars.index` with coin columns: target position as a fraction of account
  value, + long / - short, decided at the close of that bar. NaN = flat. Sum of |w| capped at 5.
- Fill = that bar's close. Fee 10 bps per fill (stress 20 bps). Funding is charged automatically on
  every position (longs pay positive funding).
- **The engine trades a coin only when its weight VALUE changes.** An unchanged weight holds the same
  number of contracts, so real exposure drifts with price. To re-set exposure to the weight on a clock,
  set module attribute `REBALANCE = "1D"` (or "4h", "168h"); every re-size costs fees. Weights that
  wiggle every bar trade every bar: round them or update them on a schedule.
- Missing bars (`bars.valid == False`) cannot trade; orders wait for the next real bar.
- `bars.funding_rate` and `bars.ext` are already aligned so row t holds only what was known at t's
  close. Use them as given. Never shift them backwards, never align by calendar date yourself.

### Outside data (`bars.ext` columns; NaN before a series starts)
| column | what | known from |
|---|---|---|
| spx, ndx, vix | S&P 500, Nasdaq Composite, VIX daily closes (FRED) | 00:00 UTC after the trading day |
| ust10y, ust2y, be10y | US 10y and 2y Treasury yields, 10y breakeven inflation, % (FRED) | 12:00 UTC the day after |
| usd_broad, wti | broad trade-weighted dollar index, WTI oil (FRED, weekly releases) | 8 days after the date |
| fng | Crypto Fear & Greed index 0-100 (alternative.me) | 02:00 UTC of its day |
| stable_usd | total USD stablecoin supply (DefiLlama) | the next day |
| cb_btc, cb_eth | Coinbase BTC-USD / ETH-USD hourly close (USD spot; compare with the Binance perp for a premium) | the close of that hour |
| btc_active, btc_tx, btc_mvrv, btc_hash, eth_active, eth_tx, eth_mvrv, eth_hash | Coin Metrics community daily on-chain: active addresses, transactions, MVRV ratio, hash rate | 2 days after the date |

## Entry format
`C:\kidze-opus\r2\contestants\<you>\strategy_primary.py` (+ optional `strategy_alt1.py`, `strategy_alt2.py`):
```python
NAME = "short-name"
DESCRIPTION = "one or two sentences"
REBALANCE = None            # or "1D" etc.
def make_weights(bars):     # must work on ANY length of data: it is also run on data cut at random
    ...                     # bars, and later on data that runs to today
    return weights          # DataFrame index=bars.index, columns=coins
```
Self-contained: import only standard libraries, the venv packages, `opus` and `.py` files in your
folder. No file reads inside make_weights (no caches, no saved models). Deterministic (seed every random
thing). Any fitting/training inside must be walk-forward: a value at time t may only use data known by t,
on a schedule fixed in calendar time (never "the last N rows of the data"). Then run:
`C:\kidze-opus\.venv\Scripts\python.exe C:\kidze-opus\r2\scripts\validate_entry.py <file>` -> must PASS.
It runs the look-ahead check (bars, funding and outside data cut / random / x3 / /3 after many bars),
determinism, dev scorecards at 1x and 2x cost, official 20%-drawdown size, fills 5 minutes late, and
the later-start views (from 2022, 2023, 2024, 2025 to H). Keep one make_weights run under ~60 s
(the check calls it about 35 times).

## How you are scored
The organizer freezes all entries, then runs them ONCE on 2025-12-16 -> 2026-12-16 at the official size.
Rank = holdout Calmar; the return itself counts as well (the aim is 30%+ a year) and at the
-35% drawdown limit. The organizer's fund picks among all entries by DEV evidence only, weighting the
recent dev years (2024-2025) as much as the whole: see SPEC.md.
**Design for the market from today on, not for 2021.** Evidence that persuades: the edge holds in the
later starts (2024 -> H and 2025 -> H), in most years, on several coins, at 2x cost and with fills
5 minutes late, on a wide plateau of parameters, and you can say who pays you and why that continues.
Big bull legs (2020-21) flatter everything long; make sure you are not just long beta.

## Rules (breaking one disqualifies the entry)
1. Data only through `load_dev()`. Never open or download any other price, funding, volume or market
   data (no `C:\kidze-td`, nothing in `C:\kidze-opus\r2\sealed`, `C:\kidze-opus\r2\data\full`, no web data).
   You MAY read indicator code or research papers online.
2. Round 1 is off limits: never open anything in `C:\kidze-opus` outside `C:\kidze-opus\r2` except
   reading the `.venv`. Specifically never read `C:\kidze-opus\contestants`, `results`, `report`,
   `PICKS.md`, `picks.json`, `README.md`, `data`.
3. Do not use what you remember about crypto or macro prices after 2025-12-15 in any decision.
4. Write only inside your own folder `C:\kidze-opus\r2\contestants\<you>\`. Never edit `r2/opus`,
   `r2/scripts`, other folders; never run git; never install packages.
5. Computer etiquette (this PC runs live trading engines): at most 2 python processes at a time;
   n_jobs/threads <= 2; keep each process under ~4 GB RAM; long sweeps in the background with a log.
6. Never schedule or send anything: no send_later, create_trigger, fire_trigger, CronCreate,
   ScheduleWakeup, send_message, SendMessage. To wait for a long command, wait inside one command
   (a loop that polls its output file, with a timeout).

## Deliver
- The entry files (validated), `ENTRY.md` (one page: idea, why it should keep working from today,
  parameters, dev scorecard incl. later starts, robustness evidence, risks), `NOTES.md` (what you tried,
  failures included).
- Final message to the organizer: <= 250 words with the entries, dev numbers and your concerns.
