from lib import *
bars=load_dev()
lc, r, sig = feats(bars)
c=bars.close
vol=bars.volume
L=48
z48=(lc.diff(48)/(sig*np.sqrt(48)))
z12=(lc.diff(12)/(sig*np.sqrt(12)))
z288=(lc.diff(288)/(sig*np.sqrt(288)))
d1=bars.resample("1D")
sma30=d1.close.rolling(30).mean(); sma100=d1.close.rolling(100).mean()
trend30 = np.log(d1.close/sma30); trend100=np.log(d1.close/sma100)
t30=d1.to_5m(trend30.shift(0)); t100=d1.to_5m(trend100)
vr = vol.rolling(48).sum()/ (vol.rolling(2016).sum()/42)   # 4h volume vs avg 4h
rows=[]
# first-crossing events: z48 < -4 and previous >= -4, cooldown 48 per coin
for coin in bars.coins:
    z=z48[coin].to_numpy(); cl=c[coin].to_numpy(); va=bars.valid[coin].to_numpy()
    last=-10**9
    idx=np.flatnonzero((z<-4)&va)
    for t in idx:
        if t-last<48: continue
        last=t
        if t+288>=len(cl): continue
        row=dict(time=c.index[t],coin=coin,z48=z[t],z12=z12[coin].iloc[t],z288=z288[coin].iloc[t],t30=t30[coin].iloc[t],t100=t100[coin].iloc[t],vr=vr[coin].iloc[t],
                 sig=sig[coin].iloc[t]*np.sqrt(12)*1e4)
        for T in [6,12,24,48,96,288]:
            row[f"f{T}"]=(cl[t+T]/cl[t]-1)*1e4
        rows.append(row)
ev=pd.DataFrame(rows); ev["year"]=ev.time.dt.year
ev.to_pickle("ev.pkl")
print(len(ev)); 
print(ev.groupby("year")[["f6","f12","f24","f48","f96","f288"]].mean().round(0))
print(ev.groupby("coin")[["f12","f24","f48","f96"]].agg(["mean","count"]).round(0))
