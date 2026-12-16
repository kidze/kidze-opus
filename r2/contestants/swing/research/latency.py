import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import pandas as pd
from opus.data import load_dev
from opus.engine import backtest, align_weights
import strategy_primary as p
bars = load_dev(); w = align_weights(p.make_weights(bars), bars)
for lag in [0,1,2,3,6,12,24]:
    m = backtest(w.shift(lag).fillna(0), bars, scale=0.436).metrics()
    m2 = backtest(w.shift(lag).fillna(0), bars, scale=0.436, start=pd.Timestamp("2024-01-01", tz="UTC")).metrics()
    print(f"lag {lag*5:4d} min: CAGR {m['cagr']:+.1%} DD {m['max_dd']:.1%} Cal {m['calmar']:.2f} | 2024->H Cal {m2['calmar']:.2f}")
m = backtest(w, bars, scale=0.436, fee=0.003).metrics(); print("3x cost Cal", round(m['calmar'],2), "CAGR", round(m['cagr'],3))
