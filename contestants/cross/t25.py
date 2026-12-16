from lab import *
dv = H1.volume*H1.close
for lb in [12,24,48,72]:
    ret = resid_sig(lb); ret["btc"]=np.nan
    vr = np.log(dv.rolling(lb).sum()/dv.rolling(720,min_periods=360).mean()/lb*720)  # abnormal volume ratio
    for name,sig in [('rev_lowvol', -ret.where(vr<vr.median(axis=1).values[:,None])),
                     ('mom_highvol', ret.where(vr>=vr.median(axis=1).values[:,None])),
                     ('rev_all', -ret), ('mom_all', ret)]:
        # xs: rank among available (those NaN -> excluded, flat)
        z = cs_z(sig.where(sig.notna()))
        z = z.fillna(0.0)
        tgt = beta_neutral(z.div(z.abs().sum(axis=1).replace(0,np.nan),axis=0).fillna(0.0))
        for reb in [24]:
            w = band_hold(tgt,reb,0.0)
            net,turn=sim(w); g,_=sim(w,fee=0)
            print(lb,name,reb,'net',gsh(net),'gross',gsh(g),'turn',stats(net,turn)['turn_yr'],pysharpe(g))
