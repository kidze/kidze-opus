import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from lib import *
rows=[]
lr = np.log(C)
alts = [c for c in COINS if c!="btc"]
rel = lr[alts].sub(lr["btc"], axis=0)
def pairw(Srel, scale=1.0):
    W = pd.DataFrame(0.0, index=C.index, columns=COINS)
    W[alts] = Srel.fillna(0)/10
    W["btc"] = -W[alts].sum(1)
    return W
for lb in [168,336,504,720,1080,1440,2160]:
    S = np.sign(rel - rel.shift(lb))
    rows.append(stats(sim(at_hours(pairw(S),"24h")), f"altvsbtc tsmom{lb}"))
for f,s in [(168,720),(240,1440),(336,1440),(720,2160),(120,480)]:
    S = np.sign(rel.ewm(span=f).mean()-rel.ewm(span=s).mean())
    rows.append(stats(sim(at_hours(pairw(S),"24h")), f"altvsbtc ema{f}/{s}"))
# basket spread
bask = lr[alts].diff().mean(1).cumsum()
sp = bask - lr["btc"]
for lb in [336,720,1440,2160]:
    s = np.sign(sp - sp.shift(lb))
    W = pd.DataFrame(0.0, index=C.index, columns=COINS)
    for a in alts: W[a] = s/10
    W["btc"] = -s/2
    rows.append(stats(sim(at_hours(W,"24h")), f"basket spread tsmom{lb}"))
# all pairs TS momentum
for lb in [336,720,1440]:
    M = lr - lr.shift(lb)
    W = pd.DataFrame(0.0, index=C.index, columns=COINS)
    for i,a in enumerate(COINS):
        for b in COINS[i+1:]:
            s = np.sign(M[a]-M[b]).fillna(0)
            W[a]+=s; W[b]-=s
    W = W.div(W.abs().sum(1).replace(0,np.nan),axis=0).fillna(0)
    rows.append(stats(sim(at_hours(W,"24h")), f"allpairs tsmom{lb}"))
pd.set_option("display.width",250)
print(pd.DataFrame(rows).to_string())
