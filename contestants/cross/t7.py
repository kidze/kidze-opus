from lab import *
c5 = np.log(B.close).loc["2020-09-01":"2022-12-31"]
for k in [1,3,12,48]:
    past = c5.diff(k)
    fut = c5.shift(-k)-c5
    out={}
    for a in ["eth","sol","xrp","ada","doge"]:
        # alt future return regressed on btc past; subtract alt's own past
        x = past["btc"]; y = fut[a]-0*fut["btc"]
        ok = x.notna()&y.notna()
        # sample non-overlapping
        idx = np.arange(0,len(x),k)
        xx=x.iloc[idx]; yy=y.iloc[idx]; ok=xx.notna()&yy.notna()
        out[a]=(round(np.corrcoef(xx[ok],yy[ok])[0,1],3), round(np.corrcoef(past[a].iloc[idx][ok], yy[ok])[0,1],3))
    print(k,out)
