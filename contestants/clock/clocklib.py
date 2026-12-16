import numpy as np, pandas as pd

def nth_weekday(year, month, weekday, n):
    """n-th (1-based; -1 = last) given weekday (Mon=0) in month, as date."""
    if n > 0:
        d = pd.Timestamp(year=year, month=month, day=1)
        off = (weekday - d.weekday()) % 7
        return d + pd.Timedelta(days=off + 7*(n-1))
    d = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    off = (d.weekday() - weekday) % 7
    return d - pd.Timedelta(days=off)

def us_dst(idx):
    """bool array: US daylight time in force at UTC timestamps idx (2am local -> 07:00/06:00 UTC switch)."""
    out = np.zeros(len(idx), bool)
    yrs = sorted(set(idx.year))
    for y in yrs:
        s = nth_weekday(y, 3, 6, 2) + pd.Timedelta(hours=7)   # 02:00 EST = 07:00 UTC
        e = nth_weekday(y, 11, 6, 1) + pd.Timedelta(hours=6)  # 02:00 EDT = 06:00 UTC
        s = s.tz_localize("UTC"); e = e.tz_localize("UTC")
        out |= (idx >= s) & (idx < e)
    return out

def eu_dst(idx):
    out = np.zeros(len(idx), bool)
    for y in sorted(set(idx.year)):
        s = (nth_weekday(y, 3, 6, -1) + pd.Timedelta(hours=1)).tz_localize("UTC")
        e = (nth_weekday(y, 10, 6, -1) + pd.Timedelta(hours=1)).tz_localize("UTC")
        out |= (idx >= s) & (idx < e)
    return out
