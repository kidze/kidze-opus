from h import *
import warnings; warnings.filterwarnings("ignore")
vol = LR.rolling(720).std()
def night(coins,Es,Lp=12,Ln=10,thr=1.0,mode='bin',cap=3.0):
    prev=LR.rolling(Lp).sum(); z=prev/(vol*np.sqrt(Lp))
    if mode=='bin': s=np.sign(z)*(z.abs()>thr)
    else: s=np.sign(z)*(z.abs().clip(upper=cap)-thr).clip(lower=0)/ (cap-thr)
    s=s.fillna(0.0)
    cols=[c for c in COINS if c in coins]
    s=s[cols].reindex(columns=COINS).fillna(0.0)
    W=0
    for E in Es:
        W = W + hold_from_entries(s,[E],Ln)/len(Es)
    return W/len(cols)
alts=['ada','doge','xrp','sol']
for Es in ([22],[20],[17],[17,19,21],[18,20,22],[17,18,19,20,21,22]):
    ev(night(alts,Es),label=f"alts Es{Es}")
print("all coins"); ev(night(COINS,[17,19,21]),label="all [17,19,21]")
print("btc eth"); ev(night(['btc','eth'],[17,19,21]),label="btceth [17,19,21]")
for thr in (0.5,0.75,1.25,1.5):
    ev(night(alts,[17,19,21],thr=thr),label=f"thr{thr}")
for Ln in (8,12):
    ev(night(alts,[17,19,21],Ln=Ln),label=f"Ln{Ln}")
for Lp in (8,16):
    ev(night(alts,[17,19,21],Lp=Lp),label=f"Lp{Lp}")
ev(night(alts,[17,19,21],mode='lin',thr=0.5,cap=2.5),label="linear .5-2.5")
