from lab import *
tg = ts_target([168,240,336,480,720]); w = band_hold(tg,48,0.0)
n1,_ = sim(w,start="2020-01-01")
alts=["eth","sol","xrp","ada","doge"]
feat = {}
feat['btcvol30'] = R1["btc"].rolling(720).std()*np.sqrt(8760)
feat['btcret90'] = LR["btc"].diff(2160)
feat['btcret30'] = LR["btc"].diff(720)
corr = R1[alts].rolling(720).corr(R1["btc"])   # may be multiindex? 
feat['avgcorr'] = pd.concat([R1[a].rolling(720).corr(R1["btc"]) for a in alts],axis=1).mean(axis=1)
feat['dispersion'] = R1[alts].sub(R1["btc"],axis=0).rolling(720).std().mean(axis=1)*np.sqrt(8760)
feat['altbtc30'] = (LR[alts].sub(LR["btc"],axis=0)).diff(720).mean(axis=1)
for k,f in feat.items():
    f = f.shift(1).reindex(n1.index)
    q = pd.qcut(f, 3, labels=['lo','mid','hi'])
    out={}
    for lab_ in ['lo','mid','hi']:
        x = n1[q==lab_]
        out[lab_]=(round(x.mean()/x.std()*np.sqrt(8760),2))
    # by year
    byyr={}
    for y in range(2020,2024):
        ff = f.loc[str(y)]; nn=n1.loc[str(y)]
        qq = pd.qcut(ff,3,labels=['lo','mid','hi'])
        byyr[y]=[round(nn[qq==l].mean()/nn[qq==l].std()*np.sqrt(8760),1) for l in ['lo','mid','hi']]
    print(k,out,byyr)
