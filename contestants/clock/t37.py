from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
base=dict(A=0.04,mode='both',thr=1.0)
Wn=book(**base)
for Es,Lps,Ln in (((13,14,15),(8,12),12),((14,),(8,),12),((10,11,12),(8,12),12),((0,1),(8,12),8),((13,14,15,16),(8,10,12),10)):
    Wa=book(Es=Es,Lps=Lps,Ln=Ln,**{k:v for k,v in base.items()})
    ev(Wa,label=f"alone Es{Es} Lps{Lps} Ln{Ln}")
    ev(0.5*Wn+0.5*Wa,label="   50/50 w night")
