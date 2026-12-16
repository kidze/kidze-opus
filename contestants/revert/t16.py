from lib import *
from opus.metrics import trades_table
bars=load_dev()
Ls=(6,12,24,48,72)
Zc = zscores2(bars,Ls)
specs=[(12,4,.06,36),(24,4,.08,48),(48,4,.09,48)]
w=sleeves3(bars,Zc,Ls,specs)
s,res,m=scored(w,bars,tag="2020-22 fit")
print("per-year/2023 (scale from 2020-22 s=%.3f):"%s)
for a,b in [("2020-01-01","2021-01-01"),("2021-01-01","2022-01-01"),("2022-01-01","2023-01-01"),("2023-01-01","2024-01-01"),("2020-01-01","2024-01-01")]:
    evalw(w*s,bars,start=a,end=b,tag=f"  {a[:4]}..{b[:4]}")
# full-dev official scale
s2,res2,m2=scored(w,bars,start="2020-01-01",end="2024-01-01",tag="DEV 2020-23 official")
tt=trades_table(res2)
print(tt.groupby("coin").agg(n=("pnl","size"),pnl=("pnl","sum"),avg=("ret","mean"),win=("pnl",lambda x:(x>0).mean())))
for fee,lag,name in [(0.002,0,"2x"),(0.001,1,"late5"),(0.002,1,"2x+late5"),(0.001,3,"late15")]:
    evalw(w.shift(lag)*s2,bars,start="2020-01-01",end="2024-01-01",fee=fee,tag="  "+name)
