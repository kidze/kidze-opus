import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import warnings; warnings.filterwarnings("ignore")
from lib import *
lr = np.log(C); ret = C.pct_change(fill_method=None); vol = ret.rolling(720).std()
def zx(S):
    Z=S.sub(S.mean(1),axis=0); return Z.div(Z.std(1),axis=0)
S = zx(sum((lr-lr.shift(l)).div(vol*np.sqrt(l)) for l in (168,336,720))) + zx(-F.rolling(168).mean())
W = at_hours(rank_ls(S,2),"24h")
rows=[stats(sim(W),"base")]
for lb in [168,720]:
    disp = (lr-lr.shift(lb)).std(1)
    rel = disp/disp.rolling(24*180, min_periods=24*60).median()
    for cap in [(0.5,1.5),(0.0,1.0)]:
        sc = rel.clip(*cap) if cap[1]>1 else (rel>1).astype(float)*0.5+0.5
        sc = at_hours(sc.to_frame(),"24h").iloc[:,0].fillna(1)
        rows.append(stats(sim(W.mul(sc,axis=0)), f"disp{lb} {cap}"))
# fng regime: scale down in extreme greed?
pd.set_option("display.width",250); print(pd.DataFrame(rows).to_string())
