from lib import *
import importlib, itertools, sys
bars=load_dev()
A=dict(start="2020-01-01",end="2024-01-01")
def official(mod):
    w=mod.make_weights(bars)
    s=scale_for_dd(w,bars,start=pd.Timestamp("2020-01-01",tz="UTC"),end=pd.Timestamp("2024-01-01",tz="UTC"))
    return w,s
out={}
for name in ["strategy_primary","strategy_alt1","strategy_alt2"]:
    mod=importlib.import_module(name)
    w,s=official(mod); print("=====",name,"scale",round(s,3))
    evalw(w*s,bars,tag="1x",**A)
    evalw(w*s,bars,fee=0.002,tag="2x cost",**A)
    evalw(w.shift(1)*s,bars,tag="5m late",**A)
    evalw(w.shift(1)*s,bars,fee=0.002,tag="2x cost + 5m late",**A)
    evalw(w.shift(3)*s,bars,tag="15m late",**A)
    for c in mod.COINS:
        w2=w.copy()
        for k in w2.columns:
            if k!=c: w2[k]=0.0
        evalw(w2*s,bars,tag=f"coin {c} alone",**A)
    for a,b in [("2020-01-01","2020-07-01"),("2020-07-01","2021-01-01"),("2021-01-01","2021-07-01"),("2021-07-01","2022-01-01"),("2022-01-01","2022-07-01"),("2022-07-01","2023-01-01"),("2023-01-01","2023-07-01"),("2023-07-01","2024-01-01")]:
        evalw(w*s,bars,start=a,end=b,tag=f"half {a[:7]}",verbose=True)
    if name!="strategy_alt1" and name!="strategy_alt2":
        base=mod.SLEEVES; rows=[]
        for thr,dm,tm,sw in itertools.product([3.5,4.0,4.5],[0.75,1.0,1.25],[0.67,1.0,1.5],[1008,2016,4032]):
            mod.THR=thr; mod.SIG_WIN=sw
            mod.SLEEVES=tuple((L,D*dm,max(2,int(T*tm))) for L,D,T in base)
            ww=mod.make_weights(bars)
            ss,r,m=scored(ww,bars,verbose=False,**A)
            rows.append(dict(thr=thr,dm=dm,tm=tm,sw=sw,calmar=m['calmar'],cagr=m['cagr'],**m['per_year']))
        mod.THR=4.0; mod.SIG_WIN=2016; mod.SLEEVES=base
        df=pd.DataFrame(rows); df.to_csv("plateau_primary.csv",index=False)
        print("PLATEAU 81 cells: calmar min/median/mean/max",df.calmar.min().round(2),df.calmar.median().round(2),df.calmar.mean().round(2),df.calmar.max().round(2),"| share>2:",(df.calmar>2).mean().round(2),"share>3:",(df.calmar>3).mean().round(2))
        print("worst year return over grid:",df[['2020','2021','2022','2023']].min().round(2).to_dict(), "cells with any negative year:", int((df[['2020','2021','2022','2023']]<0).any(axis=1).sum()))
        for col in ["thr","dm","tm","sw"]:
            print(df.groupby(col).calmar.agg(["mean","min","max"]).round(2).T.to_string())
