from lab import *
import lab
def ts_target_sub(lbs, drop):
    s = sum(np.sign(resid_sig(lb)) for lb in lbs)/len(lbs)
    s["btc"]=np.nan
    for d in drop: s[d]=np.nan
    n = s.notna().sum(axis=1)
    tgt = s.div(n,axis=0).fillna(0.0).mul((n>=1).astype(float),axis=0)
    return beta_neutral(tgt)
for drop in [[],["doge"],["sol"],["doge","sol"],["xrp","ada"],["eth"],["eth","xrp","ada"]]:
    tg=ts_target_sub([168,336,720],drop)
    w=band_hold(tg,24,0.0)
    rep(w,f'drop {drop}')
