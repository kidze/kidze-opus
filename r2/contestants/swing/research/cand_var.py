import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa
import numpy as np, pandas as pd
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import strategy_primary as sp
NAME="var"; DESCRIPTION="x"; REBALANCE=None
MODE = sys.argv[2]
def make_weights(bars):
    h = bars.resample("1h")
    coins = list(bars.coins)
    if MODE == "light":
        e = sp.signal(h, smooth=(6, 12), thresh=(1.0, 1.5)) * sp.vol_scale(h, coins)
    elif MODE.startswith("only_"):
        e = sp.signal(h) * sp.vol_scale(h, coins); coins = [MODE[5:]]
    elif MODE.startswith("drop_"):
        e = sp.signal(h) * sp.vol_scale(h, coins); coins = [c for c in coins if c != MODE[5:]]
    w = pd.DataFrame(0.0, index=e.index, columns=bars.coins)
    for c in coins: w[c] = e / len(coins)
    return h.to_5m(w.where(h.close.notna(), 0.0)).fillna(0.0)
