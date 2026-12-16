import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from lib import *
rows=[]
lr = np.log(C)
ret = C.pct_change(fill_method=None)
vol = ret.rolling(720).std()
def mom(lb): return lr - lr.shift(lb)
for reb in ["24h","72h","168h"]:
    for lbs in [(336,),(720,),(336,720),(336,720,1440),(168,336,720),(720,1440)]:
        S = sum(mom(l).div(vol*np.sqrt(l)) for l in lbs)
        for k in [2]:
            rows.append(stats(sim(at_hours(rank_ls(S,k),reb)), f"mom{lbs} {reb} rank"))
        rows.append(stats(sim(at_hours(zs_ls(S),reb)), f"mom{lbs} {reb} z"))
for reb in ["24h","72h","168h"]:
    for sm in [168,336,720]:
        S = -F.rolling(sm).mean()
        rows.append(stats(sim(at_hours(rank_ls(S,2),reb)), f"carry{sm} {reb} rank"))
        rows.append(stats(sim(at_hours(zs_ls(S),reb)), f"carry{sm} {reb} z"))
pd.set_option("display.width",250); pd.set_option("display.max_rows",200)
print(pd.DataFrame(rows).to_string())
