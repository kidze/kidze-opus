from h import *
import warnings; warnings.filterwarnings("ignore")
import night
src=open('t21.py').read()
exec(src[src.index("def build"):src.index("for name,days")])
Wn,dn,lr=build([0,1,2,3,4],thr=1.25,Lps=(8,10,12,14))
for N in (None,120,180,270,365):
    Wg = Wn if N is None else Wn.mul(night.paper_gate(Wn,lr,N_days=N)[0],axis=0)
    ev(Wg,start="2020-01-01",end="2023-01-01",label=f"2020-22 gate{N}")
    ev(Wg,start="2020-01-01",end="2024-01-01",label=f"2020-23 gate{N}")
