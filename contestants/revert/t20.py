from lib import *
import importlib, time
import strategy_primary as sp
bars=load_dev()
t=time.time(); w=sp.make_weights(bars); print("make_weights s",time.time()-t)
scored(w,bars,start="2020-01-01",end="2024-01-01",tag="primary dev23")
