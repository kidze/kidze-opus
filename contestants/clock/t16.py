from h import *
import warnings; warnings.filterwarnings("ignore")
from night import *
W,d,lr = night_weights_hourly(bars)
for N in (None,90,180,365):
    Wg = W if N is None else W.mul(paper_gate(W,lr,N_days=N)[0],axis=0)
    ev(Wg,start="2023-01-01",end="2024-01-01",label=f"2023 N{N}")
    ev(Wg,start="2020-01-01",end="2024-01-01",label=f"2020-23 N{N}")
