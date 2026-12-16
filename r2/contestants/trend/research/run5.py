import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat import trend_weights
import numpy as np
b = bars()
for short in [0.5, 1.0]:
    ws = {k: trend_weights(b, tf="4h", looks=(60,120,240), kind=k, short=short, vol_n=180) for k in ["sma","mom","dc"]}
    for combo in [("sma","mom"),("sma","dc"),("sma","mom","dc")]:
        w = sum(ws[k] for k in combo)/len(combo)
        print("combo", combo, short, fmt(ev(w, reb="1D", full=False)), flush=True)
    # TF ensemble 4h + 1D
    w1 = trend_weights(b, tf="1D", looks=(10,20,40), kind="sma", short=short, vol_n=30)
    w = (ws["sma"] + w1)/2
    print("tfmix 4h+1D", short, fmt(ev(w, reb="1D", full=False)), flush=True)
    w2 = trend_weights(b, tf="1h", looks=(240,480,960), kind="sma", short=short, vol_n=720)
    w = (ws["sma"] + w2)/2
    print("tfmix 4h+1h", short, fmt(ev(w, reb="1D", full=False)), flush=True)
