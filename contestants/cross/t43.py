from lab import *
L=[168,240,336,480,720]
w0 = band_hold(ts_target(L),48,0.0)
n0,_ = sim(w0, start="2019-06-01")
hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
def hold_s(s,upd=24): return s[(hrs%upd)==upd-1].reindex(C1.index).ffill().fillna(1.0)
sd = n0.rolling(480, min_periods=240).std()
sA = hold_s((0.01/sd).clip(0.5,2.0))
sB = hold_s((0.005/sd).clip(0.25,1.0))
print((sA/2-sB).abs().max(), sA.loc["2020":].mean(), sB.loc["2020":].mean())
for nm,s in [('A',sA),('B',sB),('none',pd.Series(1.0,index=C1.index))]:
    net,_=sim(w0.mul(s,axis=0)); print(nm, stats(net))
# with NaN fill difference: sA fillna(1.0) at start vs sB 1.0 -> A=1 means half of B's cap
print(sA.loc[:"2019-12-01"].iloc[-1], sB.loc[:"2019-12-01"].iloc[-1])
