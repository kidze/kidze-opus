from h import *
import warnings; warnings.filterwarnings("ignore")
from night import *
for kw in (dict(),dict(thr=1.0),dict(thr=1.5),dict(Ln=8),dict(Ln=16),dict(Es=(0,)),dict(Es=(23,0,1)),dict(Lps=(2,)),dict(Lps=(3,)),dict(coins=('ada','doge','xrp','sol')),dict(coins=('btc','eth'))):
    W,d,lr=midnight_weights_hourly(bars,**kw)
    ev(W,label="mid "+str(kw)); 
