from lib import *
rows=[]
vol=R.rolling(30).std()*np.sqrt(365)
def vt(sig, tv=0.5): return (sig*tv/vol).clip(-2,2)/6
for L in [10,20,40,80,160]:
    s=np.sign(C/C.shift(L)-1)
    rows.append(stats(sim(vt(s)),f"tsmom{L} LS"))
    rows.append(stats(sim(vt(s.clip(0))),f"tsmom{L} L"))
ens=sum(np.sign(C/C.shift(L)-1) for L in [10,20,40,80,160])/5
rows.append(stats(sim(vt(ens)),"ens LS"))
rows.append(stats(sim(vt(ens.clip(0))),"ens L"))
rows.append(stats(sim(vt(ens.clip(upper=0))),"ens S"))
ens2=sum(np.sign(C/C.rolling(L).mean()-1) for L in [10,20,40,80,160])/5
rows.append(stats(sim(vt(ens2)),"maens LS"))
rows.append(stats(sim(vt(ens2.clip(0))),"maens L"))
bh=pd.DataFrame(1/6,index=C.index,columns=C.columns)
rows.append(stats(sim(bh),"EW bh"))
show(rows)
