from lab import *
def rep(w,label):
    net,turn = sim(w); g,_=sim(w,fee=0); st=stats(net,turn)
    print(label,'| net',gsh(net),'gross',gsh(g),'turn',st['turn_yr'],'calmar',st['calmar'],'cagr',st['cagr'],'sc',st['scale'], pysharpe(net))
    return net
alts=["eth","sol","xrp","ada","doge"]
for lbs in [[168],[336],[720],[168,336,720],[336,720,1440]]:
    # TS sign of residual return (ratio vs btc)
    s = sum(np.sign(resid_sig(lb)) for lb in lbs)/len(lbs)
    s["btc"]=np.nan
    n = s.notna().sum(axis=1)
    tgt = s.div(n,axis=0)*1.0     # each alt weight = sign/n, gross approx 1
    tgt = beta_neutral(tgt.fillna(0.0).mul((n>=2).astype(float),axis=0))
    w = band_hold(tgt, 12, 0.0)
    rep(w, f'TSratio {lbs}')
    # ratio mean reversion
    w2 = band_hold(-tgt, 12, 0.0)
    rep(w2, f'TSratio-REV {lbs}')
