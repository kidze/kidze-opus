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
base = zx(momS((168,336,720))) + zx(-F.rolling(168).mean())
def run(S,lab,k=2): rows.append(stats(sim(at_hours(rank_ls(S,k),"24h")),lab))
run(base,"base"); run(base,"base k3",3); run(base,"base k1",1)
for a in [0.25,0.5]:
    run(base + a*zx(-(lr-lr.shift(48))), f"+rev48 {a}")
    run(base + a*zx(-(lr-lr.shift(24))), f"+rev24 {a}")
    vs = np.log(V.rolling(168).sum()/V.rolling(1440).sum())
    run(base + a*zx(vs), f"+volsurge {a}"); run(base - a*zx(vs), f"-volsurge {a}")
    run(base + a*zx(-vol), f"+lowvol {a}")
    # beta to btc
    b = ret.rolling(720).cov(ret["btc"]).div(ret["btc"].rolling(720).var(),axis=0)
    run(base + a*zx(-b), f"+lowbeta {a}")
    # funding change (rising funding)
    run(base + a*zx(-(F.rolling(24).mean()-F.rolling(168).mean())), f"+fundchg {a}")
pd.set_option("display.width",250)
print(pd.DataFrame(rows).to_string())
