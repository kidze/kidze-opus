from lib import *
bars=load_dev()
lc=np.log(bars.close)
for win in [2016,4032]:
    sig=lc.diff().rolling(win,min_periods=win//2).std()
    a=sig[["sol","xrp","ada","doge"]]
    print(win, "median all", a.stack().median(), a.median().round(5).to_dict())
