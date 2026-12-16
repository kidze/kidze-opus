from lab import *
alts=["eth","sol","xrp","ada","doge"]
def avgcorr(win):
    return pd.concat([R1[a].rolling(win, min_periods=win//2).corr(R1["btc"]) for a in alts],axis=1).mean(axis=1)
tg = ts_target([168,240,336,480,720])
for cw in [336,720,1440]:
    ac = avgcorr(cw)
    print(cw, ac.loc["2020":].describe().round(2).to_dict())
    for name,f in [('none',pd.Series(1.0,index=ac.index)),
                   ('1-c',(1-ac)/0.4),
                   ('clip(1.6-2c)', (1.6-2*ac).clip(0.2,1.0)),
                   ('clip((0.9-c)/0.3)', ((0.9-ac)/0.3).clip(0.0,1.0)),
                   ('(1-c)^2', ((1-ac)/0.4)**2)]:
        # hold f updated at same rebalance times
        ff = f.shift(0)
        ww = band_hold(tg.mul(ff.fillna(0.5),axis=0),48,0.0)
        net,turn=sim(ww); st=stats(net,turn)
        print('  ',name, 'Sh',gsh(net),'calmar',st['calmar'],'cagr',st['cagr'],'turn',st['turn_yr'],pysharpe(net))
