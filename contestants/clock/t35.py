from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
import night
Wn=book(0.04,mode='both',thr=1.0)
Wm,_,_=night.midnight_weights_hourly(bars)
Wn6=book(0.04,mode='both',thr=1.0,coins=COINS)
for k in (0,0.3,0.5):
    ev(Wn+k*Wm,label=f"alts+{k}*mid 20-22"); ev(Wn+k*Wm,start="2023-01-01",end="2024-01-01",label="   23")
for k in (0,0.3,0.5):
    ev(Wn6+k*Wm,label=f"all6+{k}*mid 20-22"); ev(Wn6+k*Wm,start="2023-01-01",end="2024-01-01",label="   23")
