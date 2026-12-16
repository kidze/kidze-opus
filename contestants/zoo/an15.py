import pandas as pd, numpy as np
d=pd.read_csv("sweep1.csv")
for mode in ("lo","ls"):
    for tf in ("1h","4h","1D"):
        x=d[(d["mode"]==mode)&(d.tf==tf)]
        print(mode,tf,"cells",len(x),"A>0 %.0f%%"%(100*(x.A_cagr>0).mean()),"B>0 %.0f%%"%(100*(x.B_cagr>0).mean()),"A cal med %.2f"%x.A_cal.median(),"B cal med %.2f"%x.B_cal.median(),"coins_pos med %.0f"%x.coins_pos.median())
# by kind
import sys; sys.path.insert(0,r"C:\kidze-opus\contestants\zoo")
import zoolib as Z
d["kind"]=d.ind.map(lambda i:Z.REG[i][3])
print(d[d.tf!="1h"].groupby(["kind","mode"]).agg(A_cagr=("A_cagr","median"),A_cal=("A_cal","median"),B_cagr=("B_cagr","median"),y22=("y2022","median")).round(2))
