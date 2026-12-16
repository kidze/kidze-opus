from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
Wz=book(0,mode='both',thr=1.25) if False else None
import night
src=open('t21.py').read()
exec(src[src.index("def build"):src.index("for name,days")])
Wz,dz,lz=build([0,1,2,3,4],thr=1.25,Lps=(8,10,12,14))
Wa=book(0.05)
Wb=book(0.04,mode='both',thr=1.0)
Wc=book(0.05,mode='both',thr=1.25)
for name,W in (("z",Wz),("abs5",Wa),("blend",0.5*Wz+0.5*Wa),("both(.04,1.0)",Wb),("both(.05,1.25)",Wc)):
    ev(W,start="2020-01-01",end="2023-01-01",label=name+" 20-22")
    ev(W,start="2023-01-01",end="2024-01-01",label=name+" 23")
