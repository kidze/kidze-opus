import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from opus.data import load_dev
from opus.engine import backtest
from _core import night_book, self_pause, to_5m_weights, ALTS
bars = load_dev()
T0=pd.Timestamp("2020-01-01",tz="UTC"); T1=pd.Timestamp("2024-01-01",tz="UTC"); T22=pd.Timestamp("2023-01-01",tz="UTC")
def mk(**kw):
    W,d,lr=night_book(bars,**kw); W=W.mul(self_pause(W,lr),axis=0); return to_5m_weights(bars,d,W)
def row(label,w,fee=0.001,s=T0,e=T1):
    m=backtest(w,bars,start=s,end=e,fee=fee).metrics()
    py={k:round(v*100) for k,v in m['per_year'].items()}
    print(f"{label:34s} CAGR {m['cagr']*100:5.1f}  DD {m['max_dd']*100:6.1f}  Calmar {m['calmar']:5.2f}  tr/wk {m['trades_per_week']:4.1f}  {py}")
w=mk()
print("--- final primary, 1x fee, dev 2020-23 / 2020-22 / 2x fee")
row("2020-2023",w); row("2020-2022 only",w,e=T22); row("2023 only",w,s=T22); row("2020-2023 2x fee",w,fee=0.002)
print("--- neighbourhood (2020-2023 1x)")
for k,vals in (('A',(0.03,0.05)),('thr',(0.75,1.25)),('Ln',(8,12)),('Lps',((8,12),(6,8,10,12,14,16)))):
    for v in vals: row(f"{k}={v}",mk(**{k:v}))
print("--- leave one coin out")
for c in ALTS: row(f"without {c}",mk(coins=tuple(x for x in ALTS if x!=c)))
print("--- coin sets")
row("6 coins",mk(coins=("btc","eth","sol","xrp","ada","doge"))); row("btc+eth only",mk(coins=("btc","eth")))
print("--- weekday filter off"); row("all 7 days",mk(weekdays=(0,1,2,3,4,5,6)))
print("--- ex DOGE squeeze 2021-01-25..02-15")
wm=w.copy(); wm[(wm.index>=pd.Timestamp("2021-01-25",tz="UTC"))&(wm.index<pd.Timestamp("2021-02-15",tz="UTC"))]=0.0
row("excl squeeze",wm)
print("--- clock placebo: shift entry hours")
for sh in (0,1,2,3,6,9,12,15,18,21,23):
    Es=tuple((e+sh)%24 for e in (15,16,17,18,19,20,21,22)); row(f"entries shifted +{sh}h",mk(Es=Es))
