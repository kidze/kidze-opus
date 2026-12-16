from h import *
import warnings; warnings.filterwarnings("ignore")
import night
from night import hold_from_entries
alts=['ada','doge','xrp','sol']
def book(A,Lps=(8,10,12,14),Ln=10,Es=(17,18,19,20,21,22),coins=alts,mode='abs',thr=1.25,wd=(0,1,2,3,4)):
    d=bars.resample("1h"); ok=d.nvalid>=11
    lr=np.log(d.close/d.close.shift(1)).where(ok&ok.shift(1,fill_value=False))
    vol=lr.rolling(720,min_periods=360).std()
    S=0
    for Lp in Lps:
        okp=ok.rolling(Lp).min().fillna(0).astype(bool)
        r=np.log(d.close/d.close.shift(Lp)).where(okp)
        if mode=='abs': S=S+np.sign(r)*(r.abs()>A*np.sqrt(Lp/12))/len(Lps)
        elif mode=='both': S=S+np.sign(r)*((r.abs()>A*np.sqrt(Lp/12))&(r.abs()/(vol*np.sqrt(Lp))>thr))/len(Lps)
    S=S.fillna(0.0)
    dayok=np.asarray(S.index.dayofweek.isin(wd)); S=S.mul(dayok,axis=0)
    cols=[c for c in d.close.columns if c in coins]
    s=S[cols].reindex(columns=d.close.columns).fillna(0.0)
    W=0
    for E in Es: W=W+hold_from_entries(s,[E],Ln)/len(Es)
    return W/len(cols)
if __name__=="__main__":
    for A in (0.03,0.04,0.05,0.06,0.08):
        W=book(A); ev(W,label=f"abs A={A}"); ev(W,fee=0.002,label="    2x")
