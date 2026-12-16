"""research: trade-level exits on the night book (hourly arrays)"""
from h import *
import warnings; warnings.filterwarnings("ignore")
alts=['ada','doge','xrp','sol']
D=bars.resample("1h"); OK=D.nvalid>=11
LRV=np.log(D.close/D.close.shift(1)).where(OK&OK.shift(1,fill_value=False))
VOL=LRV.rolling(720,min_periods=360).std()
LP=np.log(D.close)
def signals(coins=alts,Lps=(8,10,12,14),A=0.04,thr=1.0,wd=(0,1,2,3,4),Es=tuple(range(15,23)),sizing='bin'):
    S=0
    for Lp in Lps:
        okp=OK.rolling(Lp).min().fillna(0).astype(bool)
        r=np.log(D.close/D.close.shift(Lp)).where(okp)
        z=r.abs()/(VOL*np.sqrt(Lp))
        big=(r.abs()>A*np.sqrt(Lp/12.0))&(z>thr)
        S=S+np.sign(r)*big/len(Lps)
    S=S.fillna(0.0)
    S=S.mul(np.asarray(S.index.dayofweek.isin(wd)),axis=0).mul(np.asarray(S.index.hour.isin(Es)),axis=0)
    cols=[c for c in D.close.columns if c in coins]
    s=S[cols].reindex(columns=D.close.columns).fillna(0.0)
    return s/len(cols)/len(Es)
def manage(ent,Ln=10,stop=None,trail=None,stop_mode='vol',tp=None):
    """ent: T x C entry weights (signed). returns W hourly."""
    T,C=ent.shape
    e=ent.values; lp=LP.values; vol=VOL.values
    W=np.zeros((T,C))
    sgn=np.sign(e); 
    alive=np.ones((T,C),bool)&(e!=0)
    runmax=np.zeros((T,C))
    W[:]=e   # j=0
    unit=vol*np.sqrt(Ln) if stop_mode=='vol' else np.ones_like(vol)*0.01*10
    unit=np.where(np.isfinite(unit),unit,0.03)
    for j in range(1,Ln):
        lpj=np.full((T,C),np.nan); lpj[:T-j]=lp[j:]
        ret=(lpj-lp)*sgn
        ret=np.where(np.isfinite(ret),ret,0.0)
        runmax=np.maximum(runmax,ret)
        if stop is not None: alive&=~(ret<-stop*unit)
        if trail is not None: alive&=~((runmax>0)&(ret<runmax-trail*unit))
        if tp is not None: alive&=~(ret>tp*unit)
        contrib=np.where(alive,e,0.0)
        W[j:]+=contrib[:T-j]
    return pd.DataFrame(W,index=ent.index,columns=ent.columns)
if __name__=="__main__":
    s=signals()
    W0=manage(s)
    ev(W0,label="base (no mgmt)"); ev(W0,fee=0.002,label="   2x")
    for stop in (0.5,0.75,1.0,1.5,2.0):
        W=manage(s,stop=stop); ev(W,label=f"stop {stop}*vol*sqrt(Ln)"); ev(W,fee=0.002,label="   2x")
    for trail in (0.5,1.0,1.5):
        W=manage(s,trail=trail); ev(W,label=f"trail {trail}"); ev(W,fee=0.002,label="   2x")
