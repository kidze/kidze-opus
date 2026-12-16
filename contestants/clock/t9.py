from h import *
import warnings; warnings.filterwarnings("ignore")
exec(open('t7.py').read().split("alts=[")[0].split("vol = ")[0])
vol = LR.rolling(720).std()
def night2(coins,Es,Lps=(12,),Ln=10,thr=1.0,vw=720):
    vol=LR.rolling(vw).std()
    cols=[c for c in COINS if c in coins]
    S=0
    for Lp in Lps:
        z=LR.rolling(Lp).sum()/(vol*np.sqrt(Lp))
        S=S+np.sign(z)*(z.abs()>thr)/len(Lps)
    s=S.fillna(0.0)[cols].reindex(columns=COINS).fillna(0.0)
    W=0
    for E in Es: W=W+hold_from_entries(s,[E],Ln)/len(Es)
    return W/len(cols)
alts=['ada','doge','xrp','sol']
Es=[17,18,19,20,21,22]
for Lps in ((8,),(10,),(12,),(14,),(8,12),(8,10,12,14),(6,8,10,12,14,16)):
    ev(night2(alts,Es,Lps),label=f"Lps{Lps}")
for Ln in (6,8,10,12,14): ev(night2(alts,Es,(8,12),Ln=Ln),label=f"Lp8,12 Ln{Ln}")
for thr in (0.75,1.0,1.25,1.5): ev(night2(alts,Es,(8,12),thr=thr),label=f"Lp8,12 thr{thr}")
for vw in (240,720,2160): ev(night2(alts,Es,(8,12),vw=vw),label=f"Lp8,12 vw{vw}")
for Es2 in ([16,17,18,19,20,21],[15,16,17,18,19,20,21,22,23],[18,19,20,21,22,23]): ev(night2(alts,Es2,(8,12)),label=f"Es {Es2[0]}-{Es2[-1]}")
