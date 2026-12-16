from lab import *
tg = ts_target([168,240,336,480,720]); w0 = band_hold(tg,48,0.0)
n0,_ = sim(w0, start="2019-06-01")
print('sd hourly median', n0.loc["2020":].std(), n0.loc["2020":].rolling(24*30).std().median())
def vm2(w, win, cap, floor, upd=24, refwin=8760):
    sd = n0.rolling(24*win, min_periods=24*win//2).std()
    ref = sd.rolling(refwin, min_periods=2000).median()
    s = (ref/sd).clip(floor,cap)
    hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
    s = s[(hrs%upd)==upd-1].reindex(C1.index).ffill().fillna(1.0)
    return w.mul(s,axis=0)
for win in [20,30,40]:
    for cap,floor in [(1.5,0.5),(2,0.5),(2,0.33)]:
        w = vm2(w0,win,cap,floor)
        net,turn = sim(w, end="2022-12-31"); st=stats(net,turn)
        net2,_=sim(w); st2=stats(net2)
        print(win,cap,floor,'cal',st['calmar'],'turn',st['turn_yr'],'| full cal',st2['calmar'], pysharpe(net2))
