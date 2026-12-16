from lab import *
w = sum(band_hold_ph(ts_target([168,240,336,480,720]),48,0.0,p) for p in (0,12,24,36))/4
r = (C1.shift(-1)/C1-1).fillna(0)
c = (w*r)
for y in [2022,2023]:
    print(y, (c.loc[str(y)].sum()*0.62).round(3).to_dict())
m = (c.loc["2023"].sum(axis=1)*0.62).resample("ME").sum().round(3); print(m.to_dict())
print((c.loc["2023-07":"2023-08"].sum()*0.62).round(3).to_dict())
