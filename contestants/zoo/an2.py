import pandas as pd, numpy as np
pd.set_option("display.width",250); pd.set_option("display.max_rows",500)
d = pd.read_csv("sweep1.csv")
g = d.groupby(["ind","tf","mode"])
s = g.agg(ncell=("cell","count"), A_cal_med=("A_cal","median"), A_dd=("A_dd","median"), y20=("y2020","median"), y21=("y2021","median"), y22=("y2022","median"), y23=("y2023","median"),
          y22min=("y2022","min"), y23min=("y2023","min"), cp=("coins_pos","median"), tw=("trades_wk_coin","median")).reset_index()
s["miny"]=s[["y20","y21","y22","y23"]].min(axis=1)
for mode in ("ls","lo"):
    t = s[(s["mode"]==mode)].sort_values("miny", ascending=False)
    print(mode); print(t.head(30).round(2).to_string())
