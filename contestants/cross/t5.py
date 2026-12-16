from lab import *
def run(sig, reb, thr, sign, bn, label):
    z = cs_z(sig)
    z["btc"] = np.nan if bn else z["btc"]
    tgt = norm_gross(z, min_n=3)*sign
    if bn: tgt = beta_neutral(tgt)
    w = band_hold(tgt, reb, thr)
    net,turn = sim(w); g,_=sim(w,fee=0); st=stats(net,turn)
    print(label,'sign',sign,'bn',bn,'reb',reb,'| net',gsh(net),'gross',gsh(g),'turn',st['turn_yr'],'calmar',st['calmar'],'sc',st['scale'], pysharpe(net))
for lb in [24,72,168,336,720]:
    for sign in [1,-1]:
        run(resid_sig(lb), 12, 0.0, sign, True, f'resid{lb}')
