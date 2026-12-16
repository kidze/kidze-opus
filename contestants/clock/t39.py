from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
W=book(0.04,mode='both',thr=1.0)
Wm=W.copy()
m=(Wm.index>=pd.Timestamp("2021-01-25",tz="UTC"))&(Wm.index<pd.Timestamp("2021-02-15",tz="UTC"))
Wm[m]=0.0
ev(W,start="2020-01-01",end="2024-01-01",label="full")
ev(Wm,start="2020-01-01",end="2024-01-01",label="excl 3wk DOGE squeeze")
Wd=book(0.04,mode='both',thr=1.0,coins=['ada','xrp','sol'])
ev(Wd,start="2020-01-01",end="2024-01-01",label="no doge (3 alts)")
