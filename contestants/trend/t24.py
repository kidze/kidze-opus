import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
import strategy_primary as sp
bars=load_dev(); w=sp.make_weights(bars)
T=lambda s:pd.Timestamp(s,tz="UTC")
for a,b in (("2020-01-01","2021-09-06"),("2021-09-06","2023-10-14"),("2023-10-14","2024-01-01")):
    r=backtest(w,bars,start=T(a),end=T(b),scale=0.736); m=r.metrics()
    pnl=m['final_nav']-100000
    print(a,b,"net %.0f fees %.0f funding %.0f  trades %d win %.2f PF %.2f avg_ret %.3f"%(pnl,m['fees_paid'],m['funding_paid'],m['n_trades'],m['win_rate'],m['profit_factor'],m['avg_trade_ret']))
    t=r.__class__ and None
from opus.metrics import trades_table
r=backtest(w,bars,start=T("2021-09-06"),end=T("2023-10-14"),scale=0.736)
tt=trades_table(r); print(tt.groupby("coin")["pnl"].sum().round(0).to_dict()); print(tt.groupby("side")["pnl"].agg(["sum","count","mean"]).round(1))
print(tt.groupby(tt.bars>288*10)["pnl"].agg(["sum","count"]))
