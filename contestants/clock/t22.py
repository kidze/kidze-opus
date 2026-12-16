from h import *
import warnings; warnings.filterwarnings("ignore")
exec(open('t21.py').read().split("for name,days")[0].split("W,d,lr = night_weights_hourly(bars)")[0])
import night
src=open('t21.py').read()
# reuse build()
exec(src[src.index("def build"):src.index("for name,days")])
MF=[0,1,2,3,4]
for kw in (dict(thr=1.0),dict(thr=1.25),dict(thr=1.5),dict(thr=1.25,Ln=12),dict(thr=1.25,Lps=(10,)),dict(thr=1.25,Lps=(8,10,12,14)),dict(thr=1.25,Es=(16,17,18,19,20,21,22,23))):
    Wd,dd,lrr=build(MF,**kw)
    ev(Wd,label=str(kw)); ev(Wd,fee=0.002,label="  2x fee")
