from feats import *
P=pd.read_pickle("pred_H1.pkl")["lgb"]
z=P.div(P.abs().rolling(365,min_periods=60).mean().mean(axis=1),axis=0)
w_ml=(z.clip(0,2)*0.02/vol).clip(-1,1)/6
def vt(sig, tv=0.5): return (sig*tv/(vol*np.sqrt(365))).clip(-2,2)/6
ma=sum(np.sign(C/C.rolling(L).mean()-1) for L in [10,20,40,80,160])/5
w_tr=vt(ma.clip(0))
# BTC regime: allow shorts when BTC below its 100d MA
btc_dn=(C["btc"]<C["btc"].rolling(100).mean())
w_trR=vt(ma.where(bc(btc_dn).astype(bool), ma.clip(0)))
rows=[]
S={"ml":sim(w_ml),"tr":sim(w_tr),"trR":sim(w_trR)}
for k,v in S.items(): rows.append(stats(v.loc["2021":],k))
print(pd.DataFrame(S).loc["2021":].corr().round(2))
for a in [0.3,0.5,0.7]:
    rows.append(stats((a*S["ml"]+(1-a)*S["tr"]).loc["2021":],f"blend ml{a}"))
    rows.append(stats((a*sim(w_ml,fee=0.002)+(1-a)*sim(w_tr,fee=0.002)).loc["2021":],f"blend ml{a} 2x"))
show(rows)
