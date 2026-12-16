from h import *
import warnings; warnings.filterwarnings("ignore")
d1 = bars.resample("1D")
r = np.log(d1.close/d1.open).loc["2020-01-01":"2022-12-31"]
alts=['ada','doge','xrp','sol']
for name,cols in (("alts",alts),("btc,eth",['btc','eth']),("all",COINS)):
    x=r[cols].mean(axis=1)
    print(name)
    t=x.groupby([x.index.year,x.index.dayofweek]).mean().unstack()*1e4
    print(t.round(0))
# day of month
x=r.mean(axis=1)
print("dom (all) by 5-day buckets, per year")
b=(x.index.day-1)//5
print((x.groupby([x.index.year,b]).mean().unstack()*1e4).round(0))
