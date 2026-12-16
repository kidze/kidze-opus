from lib import *
import strategy_primary as sp
bars=load_dev()
Ls=(3,6,12,24,48,72,144,288)
Zc = zscores2(bars,Ls)
wp=sp.make_weights(bars)
def daily(w,s):
    r=backtest(w*s,bars,start=pd.Timestamp("2020-01-01",tz="UTC"),end=pd.Timestamp("2024-01-01",tz="UTC")).nav
    return r.resample("1D").last().pct_change().dropna()
dp=daily(wp,0.212)
cands={
 "fast": [(3,4.5,.04,12),(6,4.5,.05,18),(12,4,.055,24)],
 "fast2": [(6,4.5,.05,12),(12,4.5,.06,18),(24,4.5,.07,24)],
 "deep": [(24,4,.12,96),(48,4,.12,96),(144,4,.15,144)],
 "deep+6": [(24,4,.12,96),(48,4,.12,96),(144,4,.15,144)],
}
for k,v in cands.items():
    coins=("sol","xrp","ada","doge") if k!="deep+6" else ("btc","eth","sol","xrp","ada","doge")
    w=sleeves3(bars,Zc,Ls,v,w0=0.3,coins=coins)
    s,res,m=scored(w,bars,start="2020-01-01",end="2024-01-01",tag=k)
    d=daily(w,s); print("   corr with primary (daily):",round(d.corr(dp),2))
    evalw(w.shift(1)*s,bars,start="2020-01-01",end="2024-01-01",tag="   late5")
    evalw(w*s,bars,start="2020-01-01",end="2024-01-01",fee=.002,tag="   2x")
