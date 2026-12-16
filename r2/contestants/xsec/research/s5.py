import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import warnings; warnings.filterwarnings("ignore")
from lib import *
rows=[]
lr = np.log(C)
ret = C.pct_change(fill_method=None)
vol = ret.rolling(720).std()
def momS(lbs): return sum((lr - lr.shift(l)).div(vol*np.sqrt(l)) for l in lbs)
moms = {"m336":(336,),"m336_720":(336,720),"m168_336_720":(168,336,720),"m336_720_1440":(336,720,1440),"m240_480":(240,480)}
cars = {"c72":72,"c168":168,"c336":336}
P={}
for mn,l in moms.items():
    P[mn]=sim(at_hours(rank_ls(momS(l),2),"24h"))
for cn,s in cars.items():
    P[cn]=sim(at_hours(rank_ls(-F.rolling(s).mean(),2),"24h"))
for mn in moms:
    for cn in cars:
        rows.append(stats(0.5*P[mn]+0.5*P[cn], f"{mn}+{cn}"))
# combined score
def zx(S): 
    Z=S.sub(S.mean(1),axis=0); return Z.div(Z.std(1),axis=0)
for mn in ["m336_720","m168_336_720"]:
    for cn in ["c168"]:
        S = zx(momS(moms[mn])) + zx(-F.rolling(cars[cn]).mean())
        rows.append(stats(sim(at_hours(rank_ls(S,2),"24h")), f"score {mn}+{cn} rank"))
        rows.append(stats(sim(at_hours(rank_ls(S,1),"24h")), f"score {mn}+{cn} rank k1"))
# funding relative to own history
for lb in [720, 2160]:
    Fs = F.rolling(168).mean(); Zf = (Fs - Fs.rolling(lb).mean())/Fs.rolling(lb).std()
    p=sim(at_hours(rank_ls(-Zf,2),"24h")); rows.append(stats(p, f"carry-z{lb}"))
    rows.append(stats(0.5*P["m168_336_720"]+0.5*p, f"m168_336_720+carry-z{lb}"))
pd.set_option("display.width",250)
print(pd.DataFrame(rows).to_string())
