import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import time; t=time.time()
from opus.data import load_dev
bars = load_dev()
print("load", time.time()-t, bars.close.shape, bars.index[0], bars.index[-1])
print(bars.ext.columns.tolist())
h = bars.resample("1h")
print(type(h), [a for a in dir(h) if not a.startswith('_')])
import pandas as pd
h.close.to_parquet("h_close.parquet"); h.open.to_parquet("h_open.parquet")
h.high.to_parquet("h_high.parquet"); h.low.to_parquet("h_low.parquet"); h.volume.to_parquet("h_vol.parquet")
h.funding_rate.to_parquet("h_fund.parquet"); h.ext.to_parquet("h_ext.parquet")
print(h.close.tail(3)); print(h.ext.dropna(how='all').tail(2).T)
print("done", time.time()-t)
