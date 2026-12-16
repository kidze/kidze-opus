from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
from clocklib import us_dst
base=dict(A=0.04,mode='both',thr=1.0)
print("param neighbourhood (2020-22)")
for k,vals in (('A',(0.03,0.04,0.05)),('thr',(0.75,1.0,1.25)),('Ln',(8,10,12)),('Es',((16,17,18,19,20,21),(17,18,19,20,21,22),(18,19,20,21,22,23))),('Lps',((8,12),(8,10,12,14),(6,8,10,12,14,16)))):
    for v in vals:
        kw=dict(base); kw[k]=v
        ev(book(**kw),label=f"{k}={v}")
# DST split of gross edge
vol=LR.rolling(720).std(); cols=['ada','doge','xrp','sol']
Lp,Ln=12,10
r=LR.rolling(Lp).sum()[cols]; z=r/(vol*np.sqrt(Lp)); nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
dst=pd.Series(us_dst(LR.index),index=LR.index)
for E in (17,18,19,20,21,22):
    m=np.asarray(LR.index.hour==E)&np.asarray(LR.index.dayofweek<5)
    g=(np.sign(r)*nxt*1e4).where((r.abs()>0.04)&(z.abs()>1.0))
    out=[]
    for flag in (True,False):
        q=g[m&np.asarray(dst==flag)].loc['2020':'2022']
        out.append((round(np.nanmean(q.values),0),int(np.isfinite(q.values).sum())))
    print("E",E,"US-DST(summer) gross/n:",out[0]," winter:",out[1])
