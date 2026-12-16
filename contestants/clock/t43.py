from h import *
import warnings; warnings.filterwarnings("ignore")
from night import hold_from_entries
from t31 import book
alts=['ada','doge','xrp','sol']
def fade(Es,Lps,Ln,A,coins=alts,wd=(0,1,2,3,4,5,6)):
    d=bars.resample("1h"); ok=d.nvalid>=11
    S=0
    for Lp in Lps:
        okp=ok.rolling(Lp).min().fillna(0).astype(bool)
        r=np.log(d.close/d.close.shift(Lp)).where(okp)
        S=S-np.sign(r)*(r.abs()>A*np.sqrt(Lp/12))/len(Lps)
    S=S.fillna(0.0); S=S.mul(np.asarray(S.index.dayofweek.isin(wd)),axis=0)
    cols=[c for c in d.close.columns if c in coins]
    s=S[cols].reindex(columns=d.close.columns).fillna(0.0)
    W=0
    for E in Es: W=W+hold_from_entries(s,[E],Ln)/len(Es)
    return W/len(cols)
Wn=book(0.04,mode='both',thr=1.0,Es=(15,16,17,18,19,20,21,22))
for Es,Lps,Ln,A in (((11,12),(4,),4,0.02),((11,12),(4,),2,0.02),((9,11,12),(4,8),4,0.03),((12,),(4,),2,0.03)):
    Wf=fade(Es,Lps,Ln,A)
    ev(Wf,label=f"fade {Es} {Lps} Ln{Ln} A{A}"); ev(Wf,start="2023-01-01",end="2024-01-01",label="    2023")
    ev(Wn+0.5*Wf,label="   night+0.5fade")
