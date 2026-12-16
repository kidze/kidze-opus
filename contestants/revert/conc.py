from lib import *
import strategy_primary as sp
from opus.metrics import trades_table
bars=load_dev()
w=sp.make_weights(bars); S=0.402
res=backtest(w*S,bars,start=pd.Timestamp("2020-01-01",tz="UTC"),end=pd.Timestamp("2024-01-01",tz="UTC"))
tt=trades_table(res)
tt["day"]=tt.entry_time.dt.floor("D")
byday=tt.groupby("day").pnl.sum().sort_values(ascending=False)
tot=tt.pnl.sum()
print("total pnl",round(tot),"n days with trades",len(byday))
print("top 5 days share",(byday.head(5).sum()/tot).round(2),"top 10",(byday.head(10).sum()/tot).round(2),"top 20",(byday.head(20).sum()/tot).round(2))
print(byday.head(8).round(0))
print(byday.tail(5).round(0))
# remove top days: zero out weights on those days and rerun
for k in [0,3,5,10,20]:
    drop=set(byday.head(k).index)
    w2=w.copy()
    # zero positions whose ENTRY day is in drop: approximate by zeroing weights on calendar days of entries +1 day (holds <=6h)
    idx=w2.index
    mask=pd.Series(idx.floor("D").isin(drop),index=idx)
    w2[mask.values]=0.0
    evalw(w2*S,bars,start="2020-01-01",end="2024-01-01",tag=f"excl top{k} days")
print("trade stats: n",len(tt),"win",(tt.pnl>0).mean().round(2),"median ret bp",(tt.ret.median()*1e4).round(0),"mean ret bp",(tt.ret.mean()*1e4).round(0))
print("ret quantiles bp",(tt.ret.quantile([.01,.05,.25,.5,.75,.95,.99])*1e4).round(0).to_dict())
