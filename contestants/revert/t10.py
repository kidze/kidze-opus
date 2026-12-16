from lib import *
from opus.metrics import trades_table
bars=load_dev()
Ls=(3,6,12,24,48,72)
Zc = zscores2(bars,Ls)
w=port2(bars,Zc,Ls,24,thr=4,D=0.08,T=36)
s,res,m=scored(w,bars,tag="L24")
tt=trades_table(res).sort_values("pnl")
print(tt.head(15)[["coin","entry_time","exit_time","pnl","ret","bars"]])
nav=res.nav; dd=nav/nav.cummax()-1
print("worst dd time", dd.idxmin(), dd.min())
# dd episodes: top troughs by month
print(dd.resample("ME").min().sort_values().head(8))
print(tt.groupby("coin").agg(n=("pnl","size"),pnl=("pnl","sum"),avg=("ret","mean")))
print(tt.groupby(tt.entry_time.dt.year).agg(n=("pnl","size"),pnl=("pnl","sum"),avg=("ret","mean")))
