from lab import *
def ph(tgt,reb=48,thr=0.0,phs=(0,24)): return sum(band_hold_ph(tgt,reb,thr,p) for p in phs)/len(phs)
def xs_t(sig,res=False):
    z=cs_z(sig)
    if res: z['btc']=np.nan
    t=norm_gross(z,min_n=3 if res else 4)
    return beta_neutral(t) if res else t
S={}
S['ts']=ph(ts_target([168,240,336,480,720]),48,0.0,(0,12,24,36))
S['xs720']=ph(xs_t(LR.diff(720)))
S['xs336']=ph(xs_t(LR.diff(336)))
S['xsmulti']=ph(xs_t((cs_z(LR.diff(168))+cs_z(LR.diff(336))+cs_z(LR.diff(720)))/3))
S['skew336']=ph(xs_t(R1.rolling(336,min_periods=168).skew()))
S['xsres720']=ph(xs_t(resid_sig(720),True))
N={k:sim(w,start="2019-06-01")[0] for k,w in S.items()}
df=pd.DataFrame(N).loc["2020":]
print(df.corr().round(2))
for k in df: print(k, gsh(df[k]), pysharpe(df[k]))
def blend(keys, wts=None):
    wts = wts or [1]*len(keys)
    return sum(wt*df[k]/df[k].std() for k,wt in zip(keys,wts))/sum(wts)
for keys in [['ts'],['ts','xsmulti'],['ts','xs720'],['ts','xs720','skew336'],['ts','xsmulti','skew336'],['ts','xsmulti','skew336','xsres720']]:
    for wts in [None]:
        nb=blend(keys,wts); nb=nb*df['ts'].std()
        net=nb; print(keys,'Sh',gsh(net),'cal',stats(net)['calmar'],pysharpe(net), 'dev22 cal', stats(net.loc[:"2022-12-31"])['calmar'])
