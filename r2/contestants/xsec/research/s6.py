import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import warnings; warnings.filterwarnings("ignore")
from lib import *
rows=[]
lr = np.log(C)
ret = C.pct_change(fill_method=None)
vol = ret.rolling(720).std()
def momS(lbs): return sum((lr - lr.shift(l)).div(vol*np.sqrt(l)) for l in lbs)
def zx(S):
    Z=S.sub(S.mean(1),axis=0); return Z.div(Z.std(1),axis=0)
def score(lbs=(168,336,720), cs=168, wc=1.0):
    return zx(momS(lbs)) + wc*zx(-F.rolling(cs).mean())
S = score()
for off in [0,4,8,12,16,20]:
    rows.append(stats(sim(at_hours(rank_ls(S,2),"24h",offset=off)), f"base off{off}"))
for wc in [0.5,0.75,1.5,2.0]:
    rows.append(stats(sim(at_hours(rank_ls(score(wc=wc),2),"24h")), f"wc{wc}"))
for cs in [72,120,240]:
    rows.append(stats(sim(at_hours(rank_ls(score(cs=cs),2),"24h")), f"cs{cs}"))
for lbs in [(168,336),(240,480),(336,720),(120,240,480,960),(168,336,720,1440)]:
    rows.append(stats(sim(at_hours(rank_ls(score(lbs=lbs),2),"24h")), f"lbs{lbs}"))
rows.append(stats(sim(at_hours(rank_ls(S,2),"24h"),fee=0.002), "base 2xfee"))
rows.append(stats(sim(at_hours(rank_ls(S,2),"24h"),lag=1), "base lag1h"))
rows.append(stats(sim(at_hours(zs_ls(S),"24h")), "base zweights"))
# smoothed score (EMA 3d) to reduce churn
S2 = S.ewm(span=72).mean()
rows.append(stats(sim(at_hours(rank_ls(S2,2),"24h")), "score ema72"))
# vol targeting of base
W = at_hours(rank_ls(S,2),"24h"); p = sim(W, start="2019-01-01")
pv = p.rolling(24*30).std().shift(1)
tgt = pv.median()
for cap in [1.5,2.0]:
    sc = (tgt/pv).clip(0.3,cap)
    sc = at_hours(sc.to_frame(), "24h").iloc[:,0]
    rows.append(stats(sim(W.mul(sc,axis=0)), f"voltarget cap{cap}"))
pd.set_option("display.width",250)
print(pd.DataFrame(rows).to_string())
