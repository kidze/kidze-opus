import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import time; t=time.time()
from opus.data import load_dev
b=load_dev(); print("load",time.time()-t, len(b), b.coins)
print(b.ext.columns.tolist())
fr=b.funding_rate
print(fr.resample("1D").last().describe().T)
d=b.resample("1D"); print(d.close.tail(3)); 
import numpy as np
t=time.time(); dfr=d.funding_rate; print("htf",time.time()-t)
# yearly mean funding annualized
print((dfr.groupby(dfr.index.year).mean()*3*365).round(3))
