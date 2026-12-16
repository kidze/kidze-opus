from lab import *
alts=["eth","sol","xrp","ada","doge"]
for lb in [72,168,336,720]:
    res = resid_sig(lb)[alts]/(VOL[alts]*np.sqrt(lb))
    for thr in [1.5,2.5,3.5]:
        for sgn,nm in [(-1,'REV'),(1,'MOM')]:
            sig = np.where(res.abs()>thr, res, 0.0); sig=pd.DataFrame(sig,index=res.index,columns=alts)*sgn
            tgt = sig.div(sig.abs().sum(axis=1).replace(0,np.nan),axis=0).fillna(0.0)*0.0 + np.sign(sig)/5
            tgt["btc"]=np.nan; tgt = beta_neutral(tgt)
            w = band_hold(tgt,12,0.0)
            net,turn=sim(w); g,_=sim(w,fee=0)
            print(lb,thr,nm,'net',gsh(net),'gross',gsh(g),'turn',stats(net,turn)['turn_yr'],pysharpe(g))
