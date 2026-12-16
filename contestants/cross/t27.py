from lab import *
L=[168,240,336,480,720]
s = sum(np.sign(resid_sig(lb)) for lb in L)/len(L); s["btc"]=np.nan
n = s.notna().sum(axis=1)
for name,sg in [('both',s),('long-only-sig',s.clip(lower=0)),('short-only-sig',s.clip(upper=0))]:
    tgt = sg.div(n,axis=0).fillna(0.0).mul((n>=2).astype(float),axis=0)
    tgt = beta_neutral(tgt)
    w = band_hold(tgt,48,0.0)
    net,turn=sim(w); st=stats(net,turn,scale=0.5)
    print(name,'Sh',gsh(net),'cagr@0.5',st['cagr'],'mdd',st['mdd'],pysharpe(net), {y: round(float((1+net.loc[str(y)]*0.5).prod()-1),2) for y in range(2020,2024)})
