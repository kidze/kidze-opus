from lab import *
alts=["eth","sol","xrp","ada","doge"]
res1 = (R1[alts].sub(BETA[alts].mul(R1["btc"],axis=0))).mean(axis=1)   # avg alt residual hourly return (bar ending index+1h)
res1 = res1.loc["2020-09":]
# hour of day (bar open hour)
for key,name in [(res1.index.hour,'hour'),(res1.index.dayofweek,'dow')]:
    t = {}
    for y in range(2020,2024):
        x = res1.loc[str(y)] if y>2020 else res1.loc["2020-09":"2020-12"]
        t[y] = (x.groupby(key[res1.index.year==y] if y>2020 else key[(res1.index.year==2020)]).mean()*1e4).round(1)
    df = pd.DataFrame(t)
    print(name); print(df.T.to_string()); print(df.corr().round(2))
