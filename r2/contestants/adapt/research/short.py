from feats import *
Pd=pd.read_pickle("preds_abc.pkl")
def nz(P): return P.div(P.abs().rolling(365,min_periods=60).mean().mean(axis=1),axis=0)
za=nz(Pd["a"]).ewm(span=3,ignore_na=True).mean(); zc=nz(Pd["c"]).ewm(span=3,ignore_na=True).mean()
ma=sum(np.sign(C/C.rolling(L).mean()-1) for L in (10,20,40,80,160))/5
def build(gate=None, mlneg=0.0, trneg=0.0, models=(za,)):
    bear = bc(gate).astype(float) if gate is not None else 0.0
    w_tr=(ma.clip(0)*0.5/(vol*np.sqrt(365))).clip(0,2)/6
    w_trs=(ma.clip(upper=0)*0.5/(vol*np.sqrt(365))).clip(-2,0)/6
    w=w_tr+trneg*bear*w_trs
    tot=w/(1+len(models))
    for z in models:
        wl=(z.clip(0,2)*0.02/vol).clip(0,1)/6; ws=(z.clip(-2,0)*0.02/vol).clip(-1,0)/6
        wm=wl+mlneg*bear*ws
        tot=tot+wm.where(z.notna(),w)/(1+len(models))
    pr=(tot.shift(1)*R).sum(axis=1); k=(0.01/pr.rolling(30,min_periods=10).std()).clip(0,2).fillna(1)
    w=tot.mul(k,axis=0); return (w*120).round()/120
rows=[]
for L in [100,200]:
    g=C["btc"]<C["btc"].rolling(L).mean()
    for mn,tn in [(0,0),(0.5,0),(1,0),(0,0.5),(0,1),(1,1)]:
        for mods,ml in [((za,),"a"),((za,zc),"ac")]:
            w=build(g,mn,tn,mods); a=stats(sim(w),f"L{L} ml{mn} tr{tn} {ml}"); a["cal2x"]=stats(sim(w,fee=0.002))["cal"]; rows.append(a)
show(rows)
