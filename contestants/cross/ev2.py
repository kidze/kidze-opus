import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
B = load_dev()
def ev(w, reb, label, end=pd.Timestamp("2023-01-01",tz="UTC"), full=False):
    sc = scale_for_dd(w,B,rebalance=reb,end=end)
    out=[]
    for fee in [0.001,0.002]:
        r = backtest(w,B,fee=fee,scale=sc,rebalance=reb,end=end); mt=r.metrics()
        out.append(f'fee{fee*1e4:.0f}: cagr {mt["cagr"]:.2f} dd {mt["max_dd"]:.2f} cal {mt["calmar"]:.2f}')
    mt = backtest(w,B,fee=0.001,scale=sc,rebalance=reb,end=end).metrics()
    print(f'{label:34s} sc {sc:.2f} |', ' | '.join(out), f'| tr/wk {mt["trades_per_week"]:.1f} turn {mt["turnover_per_year"]:.0f}', {k:round(v,2) for k,v in mt['per_year'].items()})
