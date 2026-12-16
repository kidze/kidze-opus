from lib import *
import strategy_primary as sp
bars=load_dev()
# volatility-scaled version of the primary: per-bar scale factor applied at entry only
from numba import njit
@njit
def _sl(z, ret, valid, thr, drop, hold, wv):
    n=len(z); out=np.zeros(n); inpos=False; ebar=-1; lastex=-10**9; wcur=0.0
    for t in range(n):
        if inpos:
            if t-ebar>=hold and valid[t]:
                inpos=False; lastex=t
            else:
                out[t]=wcur; continue
        if (not inpos) and valid[t] and t-lastex>=hold:
            zt=z[t]
            if zt==zt and zt< -thr and ret[t]<=-drop and wv[t]==wv[t]:
                inpos=True; ebar=t; wcur=wv[t]; out[t]=wcur
    return out
lc=np.log(bars.close); sig=lc.diff().rolling(2016,min_periods=1008).std()
for pw in [0.0,0.5,1.0]:
    ref = sig[list(sp.COINS)].median().median()
    W=np.zeros(bars.close.shape)
    for L,drop,hold in sp.SLEEVES:
        r=lc.diff(L); z=(r/(sig*np.sqrt(L))).to_numpy(float); rr=r.to_numpy(float)
        for j,c in enumerate(bars.coins):
            if c in sp.COINS:
                wv=(0.3*np.clip((ref/sig[c])**pw,0.4,2.5)).to_numpy(float)
                W[:,j]+=_sl(z[:,j],rr[:,j],bars.valid[c].to_numpy(bool),4.0,drop,hold,wv)
    w=pd.DataFrame(W,index=bars.index,columns=bars.coins)
    scored(w,bars,start="2020-01-01",end="2024-01-01",tag=f"volscale pw{pw}")
