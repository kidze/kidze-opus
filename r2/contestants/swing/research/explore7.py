import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet")
lr = np.log(c); R = lr.diff().shift(-1); coins=list(c.columns)
def zz(cb,px,win):
    p = np.log(cb) - np.log(px); m = p.ewm(span=win, min_periods=win//2).mean(); s=(p-m).ewm(span=win, min_periods=win//2).std(); return (p-m)/s
Zb = {w:zz(ext.cb_btc,c.btc,w) for w in [24,48,96,168,336,720]}; Ze={w:zz(ext.cb_eth,c.eth,w) for w in Zb}
def ens(W,S,T, src="both"):
    mem=[]
    for w in W:
        z = {"both":(Zb[w]+Ze[w])/2, "btc":Zb[w], "eth":Ze[w]}[src]
        for s in S:
            q = z.ewm(span=s, min_periods=1).mean()
            for t in T:
                mem.append(pd.Series(np.where(q>t,1.0,np.where(q<-t,-1.0,np.nan)),index=z.index).ffill().fillna(0))
    return sum(mem)/len(mem)
def ev(E, label, cost=0.001):
    P = pd.DataFrame({k:E for k in coins})/6
    P = P.where(c.notna(),0).fillna(0)
    out=[]
    for cs in [cost, 2*cost]:
        pnl = (P*R).sum(axis=1) - P.diff().abs().sum(axis=1)*cs
        pnl = pnl[pnl.index>="2020-01-01"]
        nav = np.exp(pnl.cumsum()); dd = (nav/nav.cummax()-1).min(); yrs=len(pnl)/8760; cagr=nav.iloc[-1]**(1/yrs)-1
        out.append(cagr/-dd)
        if cs==cost:
            p24=pnl[pnl.index>="2024-01-01"]; n=np.exp(p24.cumsum()); c24=(n.iloc[-1]**(8760/len(p24))-1)/-(n/n.cummax()-1).min()
            q = pnl[pnl.index>="2024-01-01"].groupby(pnl[pnl.index>="2024-01-01"].index.to_period("Q")).sum().round(2).tolist()
    print(f"{label:44s} cal {out[0]:.2f} 2x {out[1]:.2f} 24+ {c24:.2f} Q24-25 {q}")
ev(ens([48,96,168,336],[3,6],[0.5,1.0]), "base")
ev(ens([48,96,168,336],[3,6],[0.5,1.0],"btc"), "btc prem only")
ev(ens([48,96,168,336],[3,6],[0.5,1.0],"eth"), "eth prem only")
ev(ens([24,48,96],[3,6],[0.5,1.0]), "short wins")
ev(ens([168,336,720],[3,6],[0.5,1.0]), "long wins")
ev(ens([48,96,168,336],[2,4,8],[0.5,1.0]), "smooth 2,4,8")
ev(ens([48,96,168,336],[6,12],[0.5,1.0]), "smooth 6,12")
ev(ens([48,96,168,336],[3,6],[0.75,1.25]), "thr .75 1.25")
ev(ens([48,96,168,336],[3,6],[1.0,1.5]), "thr 1 1.5")
ev(ens([48,96,168,336],[3,6],[0.25,0.5]), "thr .25 .5")
ev(ens([24,48,96,168,336,720],[2,3,6,12],[0.25,0.5,1.0,1.5]), "wide grid")
