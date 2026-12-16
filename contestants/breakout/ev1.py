import warnings; warnings.filterwarnings("ignore")
from lib import *
for tf in ["1h","4h"]:
    d = htf(tf); c=d.close; a = atr_df(d,14).shift(1)
    tr = (d.high-d.low)
    pos = (c-d.low)/(d.high-d.low)
    for m in [1.5,2.0,3.0]:
        sig = ((tr > m*a)).astype(float)
        up = sig.where((pos>0.75)).fillna(0)*1; dn = sig.where(pos<0.25).fillna(0)*-1
        s = (up+dn)
        s = s[(s.index>=T("2020-01-01"))&(s.index<T("2023-01-01"))]
        out=[]
        for h in [1,3,6,12,24]:
            fwd = (c.shift(-h)/c-1).loc[s.index]
            r = (s*fwd).where(s!=0)
            n = r.notna().sum().sum(); mean = np.nanmean(r.to_numpy())
            # by year consistency
            yr = [np.nanmean(r[r.index.year==y].to_numpy()) for y in (2020,2021,2022)]
            out.append(f"h{h}: {mean*1e4:+.1f}bp ({' '.join(f'{x*1e4:+.0f}' for x in yr)})")
        print(tf, "m",m, "n",n, " | ".join(out))
