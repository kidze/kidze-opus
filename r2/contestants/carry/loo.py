import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import warnings; warnings.filterwarnings("ignore")
import importlib, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
b = load_dev()
mod = importlib.import_module(sys.argv[1])
for drop in [None]+b.coins:
    bb = b if drop is None else b.subset([c for c in b.coins if c!=drop])
    w = mod.make_weights(bb)
    s = scale_for_dd(w, bb)
    m = backtest(w, bb, scale=s).metrics()
    mr = backtest(w, bb, scale=s, start=pd.Timestamp("2024-01-01",tz="UTC")).metrics()
    print(f"drop {drop}: CAGR {m['cagr']:+.0%} Cal {m['calmar']:.2f} 24+ Cal {mr['calmar']:.2f} | "+" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m['per_year'].items()), flush=True)
