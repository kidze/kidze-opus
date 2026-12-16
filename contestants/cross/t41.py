from lab import *
vol_h = H1.volume*H1.close
alts=["eth","sol","xrp","ada","doge"]
cands = {}
for lb in [168,336,720,1440]:
    cands[f'xsraw{lb}'] = ('xs', LR.diff(lb))
    s = resid_sig(lb); s['btc']=np.nan
    cands[f'xsres{lb}'] = ('xsres', s)
    cands[f'xsvolnorm{lb}'] = ('xs', LR.diff(lb)/(VOL*np.sqrt(lb)))
# BAB: low beta minus high beta
cands['bab720'] = ('xsres', -BETA.copy().assign(btc=np.nan))
cands['beta2160'] = ('xsres', -rolling_beta(2160).assign(btc=np.nan))
for win in [336,720,1440]:
    cands[f'skew{win}'] = ('xs', R1.rolling(win,min_periods=win//2).skew())
    cands[f'max{win}'] = ('xs', R1.rolling(win,min_periods=win//2).max())
    cands[f'upvol{win}'] = ('xs', R1.clip(lower=0).rolling(win,min_periods=win//2).std()/R1.rolling(win,min_periods=win//2).std())
    cands[f'sharpe{win}'] = ('xs', R1.rolling(win,min_periods=win//2).mean()/R1.rolling(win,min_periods=win//2).std())
    cands[f'hi{win}'] = ('xs', LR - LR.rolling(win,min_periods=win//2).max())  # distance from high
    cands[f'tsratio_tr{win}'] = ('xs', ((LR.sub(LR['btc'],axis=0)) - (LR.sub(LR['btc'],axis=0)).rolling(win,min_periods=win//2).mean()))
for k,(kind,sig) in cands.items():
    for sgn in [1,-1]:
        z = cs_z(sig)
        if kind=='xsres': z['btc']=np.nan
        tgt = norm_gross(z*sgn, min_n=3 if kind=='xsres' else 4)
        if kind=='xsres': tgt = beta_neutral(tgt)
        w = band_hold(tgt,48,0.3)
        net,turn = sim(w)
        ps = pysharpe(net)
        if min(ps.values())>0.0 and net.mean()>0:
            print(k,sgn,'Sh',gsh(net),'turn',stats(net,turn)['turn_yr'],ps)
