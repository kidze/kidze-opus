import warnings; warnings.filterwarnings("ignore")
from lib import *
import core
b = bars()
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
mr=(0.5,0.75,1.0)
W = {}
W["2h"] = core.make(b, tf="2h", Ns=(80,160,320), filters=F4, mratio=mr)
W["4h"] = core.make(b, tf="4h", Ns=(40,80,160), filters=F4, mratio=mr)
W["8h"] = core.make(b, tf="8h", Ns=(20,40,80), filters=F4, mratio=mr)
W["1D"] = core.make(b, tf="1D", Ns=(10,20,40), filters=F4, mratio=mr)
W["4h-slow"] = core.make(b, tf="4h", Ns=(60,120,240), filters=F4, mratio=mr)
for k,w in W.items():
    o,_ = ev(w, rebalance="1D"); show(k, o)
for combo in [("2h","4h"),("2h","4h","8h"),("4h","4h-slow"),("2h","4h","4h-slow"),("4h","8h","1D")]:
    w = sum(W[c] for c in combo)/len(combo)
    o,_ = ev(w, rebalance="1D"); show("+".join(combo), o)
