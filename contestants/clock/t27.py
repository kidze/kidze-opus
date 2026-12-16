from h import *
import warnings; warnings.filterwarnings("ignore")
import night
src=open('t21.py').read()
exec(src[src.index("def build"):src.index("for name,days")])
Wn,dn,ln_=build([0,1,2,3,4],thr=1.25,Lps=(8,10,12,14))
Wm,dm,lm=night.midnight_weights_hourly(bars)
for k in (0,0.25,0.5,1.0):
    ev(Wn+k*Wm,label=f"night+{k}*mid"); ev(Wn+k*Wm,fee=0.002,label="   2x fee")
