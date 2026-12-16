from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
res=[]
for sh in range(24):
    Es=tuple((e+sh)%24 for e in (17,18,19,20,21,22))
    W=book(0.04,mode='both',thr=1.0,Es=Es)
    r=backtest(to_w(W),bars,start=pd.Timestamp("2020-01-01",tz="UTC"),end=pd.Timestamp("2023-01-01",tz="UTC"),fee=0.001)
    m=r.metrics(); res.append((sh,Es[0],round(m['cagr']*100,1),round(m['max_dd']*100,1),round(m['calmar'],2)))
print(pd.DataFrame(res,columns=['shift','E0','cagr','dd','calmar']).to_string(index=False))
