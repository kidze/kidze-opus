from lib import *
import itertools, importlib, sys
name=sys.argv[1]
mod=importlib.import_module(name)
bars=load_dev(); A=dict(start="2020-01-01",end="2024-01-01")
base=mod.SLEEVES; base_thr=mod.THR; rows=[]
for dthr,dm,tm,sw in itertools.product([-0.5,0,0.5],[0.75,1.0,1.25],[0.67,1.0,1.5],[1008,2016,4032]):
    mod.THR=base_thr+dthr; mod.SIG_WIN=sw
    mod.SLEEVES=tuple((L,D*dm,max(2,int(T*tm))) for L,D,T in base)
    ww=mod.make_weights(bars)
    ss,r,m=scored(ww,bars,verbose=False,**A)
    rows.append(dict(dthr=dthr,dm=dm,tm=tm,sw=sw,calmar=m['calmar'],cagr=m['cagr'],**m['per_year']))
df=pd.DataFrame(rows)
print(name,"PLATEAU 81 cells: calmar min/median/mean/max",df.calmar.min().round(2),df.calmar.median().round(2),df.calmar.mean().round(2),df.calmar.max().round(2),"| share>2:",(df.calmar>2).mean().round(2),"share>3:",(df.calmar>3).mean().round(2))
print("worst year return over grid:",df[['2020','2021','2022','2023']].min().round(2).to_dict(), "cells with any negative year:", int((df[['2020','2021','2022','2023']]<0).any(axis=1).sum()))
