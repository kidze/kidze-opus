import warnings; warnings.filterwarnings("ignore")
from lib import *
import core, time
b = bars()
t=time.time(); w = core.make(b); print("t",time.time()-t)
o,_ = ev(w, rebalance="1D"); show("core default", o)
