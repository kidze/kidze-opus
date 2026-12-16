import pandas as pd, numpy as np, json
pd.set_option("display.width",250); pd.set_option("display.max_rows",500); pd.set_option("display.max_columns",30)
d = pd.read_csv("sweep1.csv")
print(len(d))
# group = (ind, tf, mode): robust stats across cells
g = d.groupby(["ind","tf","mode"])
s = g.agg(ncell=("cell","count"), A_cal_med=("A_cal","median"), A_cal_min=("A_cal","min"), A_cagr_med=("A_cagr","median"),
          B_cagr_med=("B_cagr","median"), B_cagr_min=("B_cagr","min"),
          y20=("y2020","median"), y21=("y2021","median"), y22=("y2022","median"), y23=("y2023","median"),
          cp=("coins_pos","median"), tw=("trades_wk_coin","median")).reset_index()
s = s.sort_values("A_cal_med", ascending=False)
print(s.head(60).round(2).to_string())
