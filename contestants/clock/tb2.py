from tb import *
def signals2(f,coins=alts,Lps=(8,10,12,14),A=0.04,thr=1.0,wd=(0,1,2,3,4),Es=tuple(range(15,23))):
    S=0
    for Lp in Lps:
        okp=OK.rolling(Lp).min().fillna(0).astype(bool)
        r=np.log(D.close/D.close.shift(Lp)).where(okp)
        Ax=A*np.sqrt(Lp/12.0)
        z=r.abs()/(VOL*np.sqrt(Lp))
        big=(r.abs()>Ax)&(z>thr)
        m=(r.abs()/Ax)
        S=S+np.sign(r)*big*f(m,z)/len(Lps)
    S=S.fillna(0.0)
    S=S.mul(np.asarray(S.index.dayofweek.isin(wd)),axis=0).mul(np.asarray(S.index.hour.isin(Es)),axis=0)
    cols=[c for c in D.close.columns if c in coins]
    s=S[cols].reindex(columns=D.close.columns).fillna(0.0)
    return s/len(cols)/len(Es)
fs={"bin":lambda m,z:1.0+0*m,
    "cap1.5":lambda m,z:np.minimum(m,1.5),
    "cap2":lambda m,z:np.minimum(m,2.0),
    "cap3":lambda m,z:np.minimum(m,3.0),
    "sqrt cap3":lambda m,z:np.sqrt(np.minimum(m,3.0)),
    "inv (bigger->smaller) 1/m^.5":lambda m,z:1/np.sqrt(m),
    "z cap2":lambda m,z:np.minimum(z,2.0),
    "z-scaled 1/z":lambda m,z:1.0/np.maximum(z,1.0)}
if __name__=='__main__':
    for k,f in fs.items():
        W=manage(signals2(f)); ev(W,label=k); ev(W,fee=0.002,label='   2x')
