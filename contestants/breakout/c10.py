import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
for off in [0,1,2,3]:
    w = core.make(b, tf="4h", Ns=(40,80,160), mratio=(0.5,0.75,1.0), filters=F4, offset_h=off)
    o,_ = ev(w, rebalance="1D"); show(f"donchian 4h grid offset {off}h", o)
