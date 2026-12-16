# Contestant guide

You are one contestant in a strategy tournament (rules: `SPEC.md`). Build the strategy with the best
**out-of-sample Calmar** you can, in your assigned family, using dev data only.

## Python
Always `C:\kidze-opus\.venv\Scripts\python.exe` (numpy, pandas 3, numba, scipy, statsmodels,
scikit-learn, lightgbm, matplotlib). First line of every script: `import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus`
(lowers CPU priority, caps threads). Run from your own folder.

## Data and API
```python
from opus.data import load_dev
bars = load_dev()            # panel; bars.open/high/low/close/volume/valid = DataFrames [5m open time x coin]
bars.coin("btc")             # one coin as a DataFrame
d = bars.resample("1h")      # complete hourly candles (also "15min", "4h", "1D", "168h" ...)
x = d.close["eth"].rolling(24).mean()
x5 = d.to_5m(x)              # back on the 5m grid, visible only after that hour CLOSED
from opus.engine import backtest
res = backtest(weights, bars, fee=0.001, rebalance=None)   # Result; res.metrics() -> dict; res.nav
from opus.sizing import scale_for_dd                        # constant that gives a 20% dev drawdown
from opus.checks import lookahead_check                     # run it on every idea before trusting a number
```
- Index = bar OPEN time (UTC); a value at index t is known at t+5m (the bar close).
- `weights` = DataFrame on `bars.index` with coin columns: target position as a fraction of account
  value, + long / - short, decided at the close of that bar. NaN = flat. Sum of |w| capped at 5.
- Fill = that bar's close. Fee 10 bps per fill (stress 20 bps). Funding is charged automatically.
- **The engine trades a coin only when its weight VALUE changes.** An unchanged weight holds the same
  number of contracts, so your real exposure drifts with price. If you want exposure re-set to the
  weight, set module attribute `REBALANCE = "1D"` (or "4h", "168h"); every re-size costs fees.
  Weights that wiggle every bar (e.g. raw volatility targeting) trade every bar: round them or
  update them on a schedule.
- Missing bars (`bars.valid == False`) cannot trade; orders wait for the next real bar.
- Do not use `opus.data._funding_matrix` or any funding information as a signal.

## Entry format
`contestants/<you>/strategy_primary.py` (+ optional `strategy_alt1.py`, `strategy_alt2.py`):
```python
NAME = "short-name"
DESCRIPTION = "one or two sentences"
REBALANCE = None            # or "1D" etc.
def make_weights(bars):     # bars = opus.data.Bars; must work on ANY length of data (it is also run on
    ...                     # data cut at random bars and on the 2024-2026 holdout later)
    return weights          # DataFrame index=bars.index, columns=coins
```
Self-contained: import only standard libraries, the venv packages, `opus` and files in your folder.
Deterministic (seed every random thing). Any fitting/training inside must be walk-forward: a value
at time t may only use data closed by t. Then run:
`C:\kidze-opus\.venv\Scripts\python.exe C:\kidze-opus\scripts\validate_entry.py <file>` -> must PASS.
It runs the look-ahead check (data cut / random / x3 rally / /3 crash after random bars), determinism,
dev scorecards at 1x cost, 2x cost, official 20%-drawdown size, and fills 5 minutes late.
Keep one make_weights run under ~60 s if you can (the check calls it 25 times).

## How you are scored
Organizer freezes entries, then runs them ONCE on 2024-01-01 -> 2026-12-14 with the official size.
Rank = holdout Calmar. A strategy that only worked in 2020-2021 will lose. Design for regimes you have
not seen: bull, bear, chop, crashes, low volatility.

## Rules (breaking one disqualifies the entry)
1. Market data only through `load_dev()`. Never open `C:\kidze-td` or any other price/market file on
   this PC; never download price, funding, volume or any market data from the internet. You MAY
   download indicator code or read indicator descriptions online.
2. Do not use what you remember about crypto prices after 2023 in any decision.
3. Write only inside your own folder `C:\kidze-opus\contestants\<you>\`. Never edit `opus/`,
   `scripts/`, other contestants' folders; never run git; never install packages.
4. Computer etiquette (this PC runs live trading engines): at most 2 python processes at a time;
   n_jobs/threads <= 2; keep each process under ~4 GB RAM; long sweeps in the background with a log.
5. Never use scheduling or reminder tools.

## Anti-overfitting (how to win the holdout)
- Treat 2020-2022 as your lab and 2023 as a check you look at rarely; or walk forward.
- Prefer few parameters and wide plateaus (neighbouring parameters nearly as good) over the best cell.
- An edge should show on several coins and in most years, and survive 2x cost and 5-minute-late fills.
- Explain WHY it should persist (who is on the other side). The video's winner traded a real flow.
- Combining a few uncorrelated rules inside your entry is allowed and often wins on Calmar.

## Deliver
- The entry files (validated), `ENTRY.md` (one page: idea, why it should last, parameters, dev
  scorecard, robustness evidence, risks), `NOTES.md` (what you tried, including failures).
- Final message to the organizer: <= 250 words with the entries, dev numbers and your concerns.
