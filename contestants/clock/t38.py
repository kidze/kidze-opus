from h import *
import warnings; warnings.filterwarnings("ignore")
from t31 import book
W=book(0.04,mode='both',thr=1.0)
r,m=ev(W,start="2020-01-01",end="2024-01-01",label="dev 20-23")
nav=r.nav; dd=nav/nav.cummax()-1
print("max dd at",dd.idxmin(),dd.min())
# top drawdown start
pk=nav[:dd.idxmin()].idxmax(); print("peak",pk)
daily=nav.resample("1D").last().pct_change().dropna()
print("worst days"); print((daily.nsmallest(8)*100).round(2))
print("best days"); print((daily.nlargest(8)*100).round(2))
mo=nav.resample("MS").last().pct_change().dropna()*100
print("worst months"); print(mo.nsmallest(6).round(1)); print("pct months up",(mo>0).mean())
print("share of total log-return from top 10 days:", )
lr=np.log1p(daily); top=lr.nlargest(10).sum()/lr.sum(); print(round(top,2))
