import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from clocklib import *
bars = load_dev()
c15 = bars.close.iloc[::3]   # 15m closes (bar open times at :00,:15,... -> close of the 5m bar at that open... ) 
# use close prices at 15m marks: price at time t_mark = close of 5m bar opening t_mark-5m
cl = bars.close.shift(-0)  # index open; close at open+5m
# price at time T = close of bar opening T-5m
px = bars.close.copy(); px.index = px.index + pd.Timedelta("5min")   # now indexed by close time
px = px.loc["2020-01-01":]
lp = np.log(px)
days = pd.date_range("2020-01-01","2023-12-30",freq="D",tz="UTC")
def event_profile(times, offs=range(-120,241,30)):
    times = pd.DatetimeIndex(times)
    res = {}
    base = lp.reindex(times)
    for o in offs:
        t2 = lp.reindex(times+pd.Timedelta(minutes=o))
        res[o] = (t2.values-base.values)
    return res
def summarize(name, times):
    p = event_profile(times)
    offs = list(p)
    yrs = times.year
    print("==",name,len(times))
    rows=[]
    for o in offs:
        a = np.nanmean(p[o],axis=1)  # across coins per event
        s = pd.Series(a,index=times)
        row=[o, s.mean()*1e4, *[ s[s.index.year==y].mean()*1e4 for y in (2020,2021,2022,2023)]]
        rows.append(row)
    print(pd.DataFrame(rows,columns=["off","all","y20","y21","y22","y23"]).round(1).to_string(index=False))
summarize("funding 00,08,16 UTC", pd.DatetimeIndex([d+pd.Timedelta(hours=h) for d in days for h in (0,8,16)]))
# US equity open: weekdays only
wd = days[days.weekday<5]
dst = us_dst(wd+pd.Timedelta(hours=14))
usopen = wd + pd.to_timedelta(np.where(dst,13.5,14.5),unit="h")
summarize("US open (9:30 ET)", pd.DatetimeIndex(usopen))
usclose = wd + pd.to_timedelta(np.where(dst,20,21),unit="h")
summarize("US close (16:00 ET)", pd.DatetimeIndex(usclose))
edst = eu_dst(wd+pd.Timedelta(hours=8))
lon = wd + pd.to_timedelta(np.where(edst,7,8),unit="h")
summarize("London open 8:00", pd.DatetimeIndex(lon))
