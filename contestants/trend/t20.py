from t17 import *
import trendlib as T
def build(mix=0.0, which="B", sscale=0.5, phases=(0,6,12,18), Ns=(10,20,40,80,160), ks=(1.5,2,2.5,3,3.5), mkt="btc"):
    outs=[]
    for ph in phases:
        origin=pd.Timestamp("1970-01-01",tz="UTC")+pd.Timedelta(hours=ph)
        D=bars.resample("24h",origin=origin); C,HI,LO=D.close,D.high,D.low
        S=T.signal_B(C,HI,LO,1.0,1.0,Ns,ks,20)
        if mix>0:
            if mkt=="btc": m=S["btc"]
            else: m=S[["btc","eth"]].mean(axis=1)
            Sm=pd.DataFrame({c:m for c in C.columns})
            S=(1-mix)*S+mix*Sm
        wd=T.size(S,C,sscale=sscale)
        outs.append(D.to_5m(wd.fillna(0.0)).fillna(0.0))
    w=outs[0]
    for o in outs[1:]: w=w+o
    return w/len(outs)
if __name__=="__main__":
    from t19 import trw
