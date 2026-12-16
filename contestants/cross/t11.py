from lab import *
lbs=[168,336,720]
s = sum(np.sign(resid_sig(lb)) for lb in lbs)/len(lbs); s["btc"]=np.nan
n = s.notna().sum(axis=1)
tgt = s.div(n,axis=0).fillna(0.0).mul((n>=2).astype(float),axis=0)
tgtb = beta_neutral(tgt)
w = band_hold(tgtb,12,0.0)
net,turn=sim(w)
r = (C1.shift(-1)/C1-1).fillna(0)
contrib = (w*r).loc["2020":]
print("per-coin pnl sum (gross-1 book):"); print(contrib.sum().round(3))
for y in range(2020,2024): print(y, contrib.loc[str(y)].sum().round(2).to_dict())
# long side vs short side
pos = (w.clip(lower=0)*r).loc["2020":].sum(axis=1); neg=(w.clip(upper=0)*r).loc["2020":].sum(axis=1)
print('long-leg',pos.sum().round(2),'short-leg',neg.sum().round(2))
for y in range(2020,2024): print(y, round(pos.loc[str(y)].sum(),2), round(neg.loc[str(y)].sum(),2))
print('avg w', w.loc["2020":].mean().round(3).to_dict())
