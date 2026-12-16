from lib import *
from opus.metrics import trades_table
import strategy_primary as sp
bars=load_dev()
w=sp.make_weights(bars)
res=backtest(w,bars,start=pd.Timestamp("2020-01-01",tz="UTC"),end=pd.Timestamp("2024-01-01",tz="UTC"),scale=0.212)
nav=res.nav; dd=nav/nav.cummax()-1
# top drawdown episodes
under=dd<0
ep=(under!=under.shift()).cumsum()
rows=[]
for k,g in dd[under].groupby(ep[under]):
    rows.append((g.min(),g.idxmin(),g.index[0],g.index[-1]))
rows.sort()
for r in rows[:8]: print(f"dd={r[0]*100:.1f}% trough {r[1]} from {r[2]} to {r[3]}")
tt=trades_table(res)
a=pd.Timestamp("2020-03-10",tz="UTC"); b=pd.Timestamp("2020-03-16",tz="UTC")
print(tt[(tt.entry_time>=a)&(tt.entry_time<=b)][["coin","entry_time","exit_time","pnl","ret"]])
print(tt.sort_values("pnl").head(12)[["coin","entry_time","pnl","ret"]])
print("pnl share by year", tt.groupby(tt.entry_time.dt.year).pnl.sum().round(0).to_dict())
print("top 10 trades share of total pnl", tt.sort_values("pnl",ascending=False).head(10).pnl.sum()/tt.pnl.sum())
