from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
kw=dict(A=0.04,mode='both',thr=1.0)
alts=['ada','doge','xrp','sol']
ev(book(**kw),label="all4")
for c in alts:
    ev(book(coins=[x for x in alts if x!=c],**kw),label=f"w/o {c}")
for c in alts:
    ev(book(coins=[c],**kw),label=f"only {c}")
ev(book(coins=COINS,**kw),label="all 6 coins")
ev(book(coins=['btc','eth'],**kw),label="btc+eth")
ev(book(wd=(0,1,2,3,4,5,6),**kw),label="all days")
