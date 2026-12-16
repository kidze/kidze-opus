# kidze-opus

Crypto strategy tournament on 5-minute perpetual candles (BTC, ETH, SOL, XRP, ADA, DOGE), run the way
the "AI trading tournament" video ran it: build on 2019-2023, scored once on 2024-2026.

- Rules: `SPEC.md`. Contestant instructions: `CONTESTANT_GUIDE.md`.
- Engine: `opus/` (data, account simulator, metrics, look-ahead check, sizing). Proofs: `tests/test_engine.py`.
- Entries: `contestants/<name>/`. Frozen picks: `PICKS.md` (written before the holdout is opened).
- Data is not in git: `scripts/prepare_data.py dev` copies the dev cut from `C:\kidze-td\data\raw`.

Setup: `py -3.14 -m venv .venv && .venv\Scripts\pip install numba numpy pandas pyarrow scipy statsmodels scikit-learn lightgbm matplotlib psutil`
