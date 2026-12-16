import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet")
lr = np.log(c); R = lr.diff().shift(-1); coins=list(c.columns)
def zz(cb,px,win):
    p = np.log(cb) - np.log(px); m = p.ewm(span=win, min_periods=win//2).mean(); s=(p-m).ewm(span=win, min_periods=win//2).std(); return (p-m)/s
Zb = {w:zz(ext.cb_btc,c.btc,w) for w in [48,96,168,336]}; Ze={w:zz(ext.cb_eth,c.eth,w) for w in Zb}
def disc(z,t): return pd.Series(np.where(z>t,1.0,np.where(z<-t,-1.0,np.nan)),index=z.index).ffill().fillna(0)
def ensz(zd):
    return sum(disc(zd[w].ewm(span=s,min_periods=1).mean(),t) for w in zd for s in [3,6] for t in [0.5,1.0])/16
def ev(P, label, cost=0.001):
    P = P.where(c.notna(),0).fillna(0); out=[]
    for cs in [cost,2*cost]:
        pnl = (P*R).sum(axis=1) - P.diff().abs().sum(axis=1)*cs
        pnl = pnl[pnl.index>="2020-01-01"]
        nav = np.exp(pnl.cumsum()); dd = (nav/nav.cummax()-1).min(); yrs=len(pnl)/8760; cagr=nav.iloc[-1]**(1/yrs)-1
        out.append(cagr/-dd)
        if cs==cost:
            p24=pnl[pnl.index>="2024-01-01"]; n=np.exp(p24.cumsum()); c24=(n.iloc[-1]**(8760/len(p24))-1)/-(n/n.cummax()-1).min()
            yr=pnl.groupby(pnl.index.year).sum().round(2).tolist(); base=pnl
    print(f"{label:40s} cal {out[0]:.2f} 2x {out[1]:.2f} 24+ {c24:.2f} yr {yr} gross {P.abs().sum(axis=1).mean():.2f}")
    return base
E = ensz({w:(Zb[w]+Ze[w])/2 for w in Zb})
b0 = ev(pd.DataFrame({k:E for k in coins})/6, "base")
# relative ETH-BTC premium pair
D = ensz({w:(Ze[w]-Zb[w])/np.sqrt(2) for w in Zb})
P = pd.DataFrame(0.0, index=c.index, columns=coins); P["eth"]=D/2; P["btc"]=-D/2
b1 = ev(P, "eth-btc relative premium pair")
print("corr base vs pair", round(b0.corr(b1),2))
# trend agreement filter
bk = lr.mean(axis=1)
for L in [72,168]:
    tr = np.sign(bk-bk.shift(L))
    F = E.where(np.sign(E)==tr, 0)
    ev(pd.DataFrame({k:F for k in coins})/6, f"agree trend L{L}")
    F = E.where(np.sign(E)!=tr, 0)
    ev(pd.DataFrame({k:F for k in coins})/6, f"against trend L{L}")
# US hours only vs not
hr = pd.Series(E.index.hour, index=E.index)
# hold-time: signal only refreshed at certain hours? Test weekday vs weekend
wk = pd.Series(E.index.dayofweek>=5, index=E.index)
ev(pd.DataFrame({k:E.where(~wk,0) for k in coins})/6, "weekdays only")
# BTC/ETH weighted heavier
P = pd.DataFrame({k:E*(0.25 if k in("btc","eth") else 0.125) for k in coins}); ev(P,"btc/eth heavier")
