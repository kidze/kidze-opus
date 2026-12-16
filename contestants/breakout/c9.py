import warnings; warnings.filterwarnings("ignore")
from lib import *
import importlib.util
spec = importlib.util.spec_from_file_location("sp", "strategy_primary.py"); sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
b = bars()
w = sp.make_weights(b)
o,r = ev(w, end="2024-01-01", rebalance="1D"); show("official dev 2020-23", o)
nav = r.nav
dd = nav/nav.cummax()-1
print("max dd time", dd.idxmin(), dd.min())
pk = nav.loc[:dd.idxmin()].idxmax(); print("peak", pk)
# top 5 drawdown troughs by month
m = nav.resample("MS").last(); print((m/m.shift(1)-1).round(3).to_string())
