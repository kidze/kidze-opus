from lab import *
L=[168,240,336,480,720]
w0 = sum(band_hold_ph(ts_target(L),48,0.0,p) for p in (0,12,24,36))/4
n0,_ = sim(w0, start="2019-06-01")
print('median 30d sd', n0.loc["2020":].rolling(720).std().median(), 'mean', n0.loc["2020":].rolling(720).std().mean())
def brake(win,k,floor,upd=24):
    sd = n0.rolling(win, min_periods=win//2).std()
    s = (k/sd).clip(upper=1.0).clip(lower=floor)
    hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
    s = s[(hrs%upd)==upd-1].reindex(C1.index).ffill().fillna(1.0)
    return s
print('base', stats(sim(w0,end="2022-12-31")[0]), stats(sim(w0)[0])['calmar'])
for win in [240,720]:
    for k in [0.002,0.003,0.004,0.005,0.007]:
        for floor in [0.25]:
            s = brake(win,k,floor); w = w0.mul(s,axis=0)
            net,turn=sim(w,end="2022-12-31"); st=stats(net,turn); net2,_=sim(w); st2=stats(net2)
            print(win,k,floor,'cal',st['calmar'],'turn',st['turn_yr'],'full cal',st2['calmar'],'avg s',round(s.loc["2020":].mean(),2), {y: round(float((1+net2.loc[str(y)]*st2['scale']).prod()-1),2) for y in range(2020,2024)})
