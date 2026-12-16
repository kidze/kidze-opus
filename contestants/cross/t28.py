from lab import *
tg = ts_target([168,240,336,480,720]); w0 = band_hold(tg,48,0.0)
n0,_ = sim(w0, start="2019-06-01")
def vm(w, win, cap, floor, upd=24):
    sd = n0.rolling(24*win, min_periods=24*win//2).std()
    s = (0.01/sd).clip(floor,cap)
    hrs = ((C1.index - pd.Timestamp("1970-01-01", tz="UTC"))//pd.Timedelta("1h")).to_numpy()
    s = s[(hrs%upd)==upd-1].reindex(C1.index).ffill().fillna(1.0)
    return w.mul(s,axis=0)
print('base', stats(sim(w0)[0].loc[:"2022-12-31"],sim(w0)[1]))
for win in [20,40,90]:
    for cap,floor in [(2,0.5),(3,0.3),(1.5,0.67)]:
        for upd in [24,72]:
            w = vm(w0,win,cap,floor,upd)
            net,turn = sim(w, end="2022-12-31"); st=stats(net,turn)
            net2,_=sim(w); st2=stats(net2)
            print(win,cap,floor,upd,'cal',st['calmar'],'turn',st['turn_yr'],'| full cal',st2['calmar'], pysharpe(net2))
