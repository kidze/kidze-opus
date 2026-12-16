from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
for Es in ((15,16,17,18,19,20,21,22),(16,17,18,19,20,21,22),(14,15,16,17,18,19,20,21,22),(15,17,19,21),(16,18,20,22),(17,18,19,20,21,22)):
  for Ln in (10,):
    W=book(0.04,mode='both',thr=1.0,Es=Es,Ln=Ln)
    ev(W,label=f"Es{Es[0]}-{Es[-1]} n{len(Es)} Ln{Ln}"); ev(W,fee=0.002,label="    2x")
