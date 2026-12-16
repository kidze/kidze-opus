from h import *
import warnings; warnings.filterwarnings("ignore")
alts=['ada','doge','xrp','sol']
def night3(coins,Es,Lps=(8,12),Ln=10,a=1.0,b=2.0,p=1.0,vw=720,norm=True):
    vol=LR.rolling(vw).std()
    cols=[c for c in COINS if c in coins]
    S=0
    for Lp in Lps:
        z=LR.rolling(Lp).sum()/(vol*np.sqrt(Lp))
        mag=(z.abs()-a).clip(lower=0,upper=b)
        S=S+np.sign(z)*(mag**p)/len(Lps)
    s=S.fillna(0.0)[cols].reindex(columns=COINS).fillna(0.0)
    W=0
    for E in Es: W=W+hold_from_entries(s,[E],Ln)/len(Es)
    return W/len(cols)
Es=[17,18,19,20,21,22]
for a,b,p in ((1.0,1.0,1),(0.5,2.0,1),(1.0,2.0,1),(0.0,3.0,1),(0.5,3.0,1),(1.0,3.0,1),(1.0,3.0,2),(0.5,2.5,1.5)):
    ev(night3(alts,Es,a=a,b=b,p=p),label=f"a{a} b{b} p{p}")
