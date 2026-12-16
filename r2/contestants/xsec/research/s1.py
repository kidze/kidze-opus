import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from lib import *
rows=[]
lr = np.log(C)
for lb in [24, 72, 168, 336, 720, 1440, 2160]:
    for kind in ["mom","rev"]:
        S = lr - lr.shift(lb)
        if kind=="rev": S=-S
        for k in [1,2]:
            W = at_hours(rank_ls(S,k), "24h")
            rows.append(stats(sim(W), f"{kind} lb{lb} k{k}"))
# carry: short high funding
for sm in [1, 24, 72, 168]:
    S = -F.rolling(sm).mean()
    for k in [1,2]:
        rows.append(stats(sim(at_hours(rank_ls(S,k),"24h")), f"carry sm{sm} k{k}"))
# low vol
ret = C.pct_change(fill_method=None)
for lb in [168, 720]:
    S = -ret.rolling(lb).std()
    rows.append(stats(sim(at_hours(rank_ls(S,2),"24h")), f"lowvol lb{lb}"))
# volume surge
for lb in [24,168]:
    S = (V.rolling(lb).sum()/V.rolling(720).sum())
    rows.append(stats(sim(at_hours(rank_ls(S,2),"24h")), f"volsurge lb{lb}"))
    rows.append(stats(sim(at_hours(rank_ls(-S,2),"24h")), f"-volsurge lb{lb}"))
pd.set_option("display.width",250); pd.set_option("display.max_rows",200)
print(pd.DataFrame(rows).to_string())
