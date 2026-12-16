import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import importlib.util, time, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
path = sys.argv[1]; spec = importlib.util.spec_from_file_location("m", path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
bars = load_dev(); t = time.time(); w = mod.make_weights(bars); print("secs", time.time() - t)
for reb in ([None, "1D"] if len(sys.argv) < 3 else [None if sys.argv[2] == "None" else sys.argv[2]]):
    s = scale_for_dd(w, bars, rebalance=reb)
    m = backtest(w, bars, scale=s, rebalance=reb).metrics()
    m2 = backtest(w, bars, scale=s, rebalance=reb, fee=0.002).metrics()
    ml = backtest(w.shift(1).fillna(0), bars, scale=s, rebalance=reb).metrics()
    r = backtest(w, bars, scale=s, rebalance=reb, start=pd.Timestamp("2024-01-01", tz="UTC")).metrics()
    r5 = backtest(w, bars, scale=s, rebalance=reb, start=pd.Timestamp("2025-01-01", tz="UTC")).metrics()
    print(f"reb={reb} s={s:.3f} CAGR {m['cagr']:.3f} DD {m['max_dd']:.3f} cal {m['calmar']:.2f} | 2x {m2['calmar']:.2f} late {ml['calmar']:.2f} | 2024->H {r['calmar']:.2f} cagr {r['cagr']:.3f} | 2025->H {r5['cagr']:.3f} | tpw {m['trades_per_week']:.1f} n {m['n_trades']}")
    print("  years", m["per_year"])
