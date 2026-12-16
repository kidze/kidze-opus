import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, json, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
bars = load_dev(); rets = {}
for f in ("strategy_primary", "strategy_alt1", "strategy_alt2"):
    p = rf"C:\kidze-opus\r2\contestants\macro\{f}.py"
    spec = importlib.util.spec_from_file_location(f, p); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    w = mod.make_weights(bars); s = json.load(open(p.replace(".py", ".scorecard.json")))["official_scale"] if f != "strategy_alt1" else 0.73
    nav = backtest(w, bars, scale=s, rebalance=mod.REBALANCE).nav
    rets[f] = nav.resample("1D").last().pct_change()
    # EW buy-hold for beta reference
df = pd.DataFrame(rets).dropna()
bh = bars.close.resample("1D").last().pct_change(fill_method=None).mean(axis=1).reindex(df.index)
df["ew_bh"] = bh
print(df.corr().round(2))
print("recent (2024+):"); print(df[df.index >= pd.Timestamp("2024-01-01", tz="UTC")].corr().round(2))
