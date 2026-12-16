from lab import *
def xs_t(sig):
    return norm_gross(cs_z(sig),min_n=4)
for win in [120,168,240,336,480,720,1080,1440]:
    for nm,sig in [('skew',R1.rolling(win,min_periods=win//2).skew()),
                   ('resskew',(R1.sub(BETA.mul(R1["btc"],axis=0))).rolling(win,min_periods=win//2).skew())]:
        w = sum(band_hold_ph(xs_t(sig),48,0.3,p) for p in (0,24))/2
        net,turn=sim(w); st=stats(net,turn)
        print(win,nm,'Sh',gsh(net),'turn',st['turn_yr'],pysharpe(net))
