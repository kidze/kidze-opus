from lib import *
import time
bars=load_dev()
w = pd.DataFrame(0.0,index=bars.index,columns=bars.coins); w["btc"]=1.0
t=time.time(); evalw(w,bars,tag="btc bh"); print(time.time()-t)
t=time.time(); s=scale_for_dd(w,bars,start=pd.Timestamp("2020-01-01",tz="UTC"),end=pd.Timestamp("2023-01-01",tz="UTC")); print(s, time.time()-t)
