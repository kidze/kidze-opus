import sys, importlib.util
sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
from opus.sizing import scale_for_dd
def load(path):
    spec = importlib.util.spec_from_file_location("m", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def main(path, reb_override="keep"):
    m = load(path); b = load_dev()
    w = m.make_weights(b)
    reb = getattr(m,"REBALANCE",None) if reb_override=="keep" else (None if reb_override=="None" else reb_override)
    sc = scale_for_dd(w,b,rebalance=reb)
    print(path, 'REB',reb, 'scale', round(sc,3), 'maxgross', round(float(w.abs().sum(axis=1).max())*sc,2))
    for fee in [0.001,0.002]:
        r = backtest(w,b,fee=fee,scale=sc,rebalance=reb); mt=r.metrics()
        print(f' fee {fee}: cagr {mt["cagr"]:.3f} dd {mt["max_dd"]:.3f} calmar {mt["calmar"]:.2f} sharpe {mt["sharpe"]:.2f} tr/wk {mt["trades_per_week"]:.1f} turn/yr {mt["turnover_per_year"]:.0f} fees {mt["fees_paid"]:.0f} fund {mt["funding_paid"]:.0f}', {k:round(v,2) for k,v in mt['per_year'].items()})
    return w,b,sc
if __name__=="__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else "keep")
