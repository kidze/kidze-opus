from lib import *
import strategy_primary as sp
import itertools
bars=load_dev()
base=sp.SLEEVES
rows=[]
for thr,dm,tm,sw in itertools.product([3.5,4.0,4.5],[0.75,1.0,1.25],[0.67,1.0,1.5],[1008,2016,4032]):
    sp.THR=thr; sp.SIG_WIN=sw
    sp.SLEEVES=tuple((L,D*dm,max(2,int(T*tm))) for L,D,T in base)
    w=sp.make_weights(bars)
    s,r,m=scored(w,bars,start="2020-01-01",end="2024-01-01",verbose=False)
    rows.append(dict(thr=thr,dm=dm,tm=tm,sw=sw,calmar=m['calmar'],cagr=m['cagr'],tw=m['trades_per_week'],**{k:v for k,v in m['per_year'].items()}))
df=pd.DataFrame(rows); df.to_csv("plateau.csv",index=False)
print(df.calmar.describe())
print("min per-year over grid:", df[['2020','2021','2022','2023']].min().round(2).to_dict())
print("share calmar>2:", (df.calmar>2).mean(), " >3:", (df.calmar>3).mean())
for col in ["thr","dm","tm","sw"]:
    print(df.groupby(col).calmar.agg(["mean","min","max"]).round(2))
sp.THR=4.0; sp.SIG_WIN=2016; sp.SLEEVES=base
