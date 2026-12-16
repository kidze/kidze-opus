from lab import *
import time
for lbs in [(20,),(40,),(80,),(160,),(20,40,80,160),(10,20,40,80,160,320)]:
    for mode in ("sign","tanh"):
        wd = tsmom_w(lbs, mode=mode)
        t=time.time()
        m = ev(to_w(wd), end="2023-01-01"); m2 = ev(to_w(wd), start="2023-01-01", end="2024-01-01")
        print(lbs, mode, row(m), "| 2023 cagr %.0f%% dd %.0f%%"%(m2['cagr']*100, m2['max_dd']*100))
