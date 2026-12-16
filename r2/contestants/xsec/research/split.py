import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import warnings, itertools; warnings.filterwarnings("ignore")
from lib import *
lr = np.log(C); ret = C.pct_change(fill_method=None); vol = ret.rolling(720).std()
MOM = {l: (lr - lr.shift(l)).div(vol*np.sqrt(l)) for l in [120,168,240,336,480,720,1440]}
def zx(S):
    Z=S.sub(S.mean(1),axis=0); return Z.div(Z.std(1),axis=0)
CAR = {h: zx(-F.rolling(h).mean()) for h in [72,168,336]}
rows=[]
for lbs in [(168,),(336,),(720,),(168,336),(336,720),(168,336,720),(120,240,480),(168,336,720,1440),(240,480)]:
    zm = zx(sum(MOM[l] for l in lbs))
    for h in [72,168,336]:
        for wc in [0,0.5,1.0,1.5]:
            S = zm + wc*CAR[h]
            for k in [2,3]:
                W = at_hours(rank_ls(S,k),"24h")
                p = sim(W)
                def sh(x): d=x.resample("1D").sum(); return d.mean()/d.std()*np.sqrt(365)
                rows.append(dict(lbs=str(lbs),h=h,wc=wc,k=k,sh_in=sh(p[:"2022"]),sh_out=sh(p["2023":]),sh_2025=sh(p["2025":])))
df = pd.DataFrame(rows).round(2)
print("corr in vs out Sharpe:", df.sh_in.corr(df.sh_out).round(2))
print(df.sort_values("sh_in",ascending=False).head(10).to_string())
print("median out-of-sample Sharpe all configs:", df.sh_out.median(), " share >0:", (df.sh_out>0).mean().round(2), " share >1:", (df.sh_out>1).mean().round(2))
print("chosen:"); print(df[(df.lbs=="(168, 336, 720)")&(df.h==168)&(df.wc==1.0)].to_string())
print("carry-free (wc=0) median out:", df[df.wc==0].sh_out.median(), " with carry median out:", df[df.wc>0].sh_out.median())
