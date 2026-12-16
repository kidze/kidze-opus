import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import time, pandas as pd
from opus.data import load_dev
t=time.time(); bars=load_dev(); print("load", time.time()-t, bars.close.shape)
d=bars.resample("1D")
out={"close":d.close,"high":d.high,"low":d.low,"ext":d.ext,"fr":d.funding_rate,"listed":bars.listed.resample("1D").last()}
# mean funding per day: average of 5m signal *3 approx
out["fr_mean"]=bars.funding_rate.resample("1D").mean()
pd.to_pickle(out,"daily.pkl")
print(d.ext.dropna(how="all").tail(3).T)
print(d.ext.apply(lambda s: s.first_valid_index()))
print(d.close.apply(lambda s: s.first_valid_index()))
