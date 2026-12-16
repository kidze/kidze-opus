import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from lib import *
rows=[]
lr = np.log(C)
def tranche(S, k=2, n=7, step=24):
    Ws = [at_hours(rank_ls(S,k), f"{n*step}h", offset=i*step) for i in range(n)]
    return sum(Ws)/n
pnls={}
for lb in [168,240,288,336,408,480,576,720]:
    S = lr - lr.shift(lb)
    p = sim(tranche(S)); pnls[lb]=p
    rows.append(stats(p, f"mom{lb} tr7x24"))
S = sum(lr - lr.shift(l) for l in [240,336,480])
p=sim(tranche(S)); rows.append(stats(p,"mom240+336+480 tr7"))
rows.append(stats(sim(tranche(S,n=3,step=24)),"mom240+336+480 tr3x24 (3d)"))
rows.append(stats(sim(tranche(S,n=14,step=24)),"mom240+336+480 tr14x24"))
rows.append(stats(sim(tranche(S,k=1)),"mom240+336+480 tr7 k1"))
rows.append(stats(sim(tranche(S),fee=0.002),"mom240+336+480 tr7 2xfee"))
rows.append(stats(sim(tranche(S),lag=1),"mom240+336+480 tr7 lag1h"))
# carry combo
Sc = -F.rolling(168).mean()
pc = sim(tranche(Sc)); rows.append(stats(pc,"carry168 tr7"))
print("corr mom/carry", p.resample("1D").sum().corr(pc.resample("1D").sum()))
rows.append(stats(0.5*p+0.5*pc,"50/50 mom+carry"))
rows.append(stats(0.7*p+0.3*pc,"70/30 mom+carry"))
pd.set_option("display.width",250)
print(pd.DataFrame(rows).to_string())
