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
S = zx(momS((168,336,720))) + zx(-F.rolling(168).mean())
Wx = at_hours(rank_ls(S,2),"8h").rolling(3).mean()
Wx = at_hours(rank_ls(S,2),"24h")
px = sim(Wx)
rows.append(stats(px,"xs book"))
# TS trend per coin
for lbs in [(336,720,1440),(720,1440,2160),(168,336,720)]:
    T = np.sign(sum(lr-lr.shift(l) for l in lbs))
    Wt = at_hours((T.div(C.notna().sum(1),axis=0)).fillna(0),"24h")
    pt = sim(Wt); rows.append(stats(pt, f"ts{lbs}"))
    print(lbs, "corr", round(px.resample("1D").sum().corr(pt.resample("1D").sum()),2))
    for a in [0.3,0.5]:
        rows.append(stats(px + a*pt, f"xs + {a} ts{lbs}"))
# BTC-only trend tilt
for lbs in [(720,1440,2160)]:
    T = np.sign(sum(lr["btc"]-lr["btc"].shift(l) for l in lbs))
    Wb = pd.DataFrame(0.0,index=C.index,columns=COINS); Wb["btc"]=T.fillna(0)
    pb=sim(at_hours(Wb,"24h")); rows.append(stats(pb,"btc ts"))
    for a in [0.3,0.5]: rows.append(stats(px + a*pb, f"xs + {a} btcts"))
pd.set_option("display.width",250)
print(pd.DataFrame(rows).to_string())
