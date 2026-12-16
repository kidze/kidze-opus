import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat import trend_weights
b = bars()
bpd = {"4h":6,"6h":4,"8h":3,"12h":2}
def ens(tfs, lookset, short, vn):
    ws = [trend_weights(b, tf=tf, looks=tuple(L*bpd[tf] for L in lk), kind="sma", short=short, vol_n=vn*bpd[tf]) for tf in tfs for lk in lookset]
    return sum(ws)/len(ws)
for short in [0.5, 1.0]:
  for vn in [30, 20]:
    for lookset in [[(10,20,40)], [(10,20,40),(15,30,60)], [(8,16,32),(12,24,48),(16,32,64)]]:
        w = ens(["4h","6h","8h","12h"], lookset, short, vn)
        print("ens4", lookset, short, vn, fmt(ev(w, reb="1D", full=True)), flush=True)
