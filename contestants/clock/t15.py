from h import *
import warnings; warnings.filterwarnings("ignore")
from night import *
W,d,lr = night_weights_hourly(bars)
ev(W,label="base night")
for N in (60,90,180,365):
    g,roll=paper_gate(W,lr,N_days=N)
    ev(W.mul(g,axis=0),label=f"gated N{N}")
    print("  gate off share 2020-22:", round(1-g.loc['2020':'2022'].mean(),3))
