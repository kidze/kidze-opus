import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
import strategy_primary as sp
bars=load_dev(); w=sp.make_weights(bars)
r=backtest(w,bars,scale=0.736)
nav=r.nav.resample("1D").last(); dd=nav/nav.cummax()-1
print(dd.resample("ME").min().round(3).to_string())
i=dd.idxmin(); print("maxdd",i,nav[:i].idxmax())
print((nav.resample("ME").last().pct_change()).round(3).to_string())
