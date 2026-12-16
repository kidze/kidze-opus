import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet")
lr = np.log(c); R = lr.diff().shift(-1); coins = list(c.columns)
def z_of(win):
    out=[]
    for cb, px in [(ext.cb_btc, c.btc), (ext.cb_eth, c.eth)]:
        p = np.log(cb) - np.log(px)
        m = p.ewm(span=win, min_periods=win//2).mean(); s = (p-m).ewm(span=win, min_periods=win//2).std()
        out.append((p-m)/s)
    return (out[0]+out[1])/2
def disc(z, sm, thr):
    zz = z.ewm(span=sm).mean()
    return pd.Series(np.where(zz>thr,1.0,np.where(zz<-thr,-1.0,np.nan)), index=z.index).ffill().fillna(0)
def ev(pos, label, ivol=False, cost=0.001):
    if isinstance(pos, pd.Series): P = pd.DataFrame({k:pos for k in coins})
    else: P = pos
    if ivol:
        vol = R.shift(1).rolling(24*30, min_periods=24*7).std()  # past only (R shifted back to realized)
        vol = lr.diff().rolling(24*30, min_periods=24*7).std()
        iv = (1/vol); iv = iv.div(iv.sum(axis=1), axis=0)
        P = P*iv
    else: P = P/6
    P = P.where(c.notna(),0).fillna(0)
    pnl = (P*R).sum(axis=1) - P.diff().abs().sum(axis=1)*cost
    pnl = pnl[pnl.index>="2020-01-01"]
    nav = np.exp(pnl.cumsum()); dd = (nav/nav.cummax()-1).min()
    yrs = len(pnl)/8760; cagr = nav.iloc[-1]**(1/yrs)-1
    p24 = pnl[pnl.index>="2024-01-01"]; n24=np.exp(p24.cumsum()); dd24=(n24/n24.cummax()-1).min(); c24=n24.iloc[-1]**(8760/len(p24))-1
    yr = pnl.groupby(pnl.index.year).sum().round(2).tolist()
    to = P.diff().abs().sum(axis=1)[P.index>="2020-01-01"].sum()/yrs
    print(f"{label:30s} cagr {cagr:6.1%} dd {dd:6.1%} cal {cagr/-dd:5.2f} | 24+ cal {c24/-dd24:5.2f} | yr {yr} | TO/yr {to:.0f} | mean|pos| {P.abs().sum(axis=1).mean():.2f}")
    return pnl
Z = {w:z_of(w) for w in [48,96,168,336]}
ens=[]
for w in [48,96,168,336]:
    for sm in [3,6]:
        for thr in [0.5,1.0]:
            ens.append(disc(Z[w],sm,thr))
E = sum(ens)/len(ens)
ev(E, "ensemble16")
ev(E, "ensemble16 ivol", ivol=True)
ev(E.round(1), "ensemble16 round.1")
ev(E.clip(lower=0), "ens long-only")
ev(E.clip(upper=0), "ens short-only")
ev(pd.Series(1.0,index=E.index), "buy&hold basket")
ev(E, "ensemble16 2x cost", cost=0.002)
for w in [48,96,168,336]:
    e = sum(disc(Z[w],sm,thr) for sm in [3,6] for thr in [0.5,1.0])/4
    ev(e, f"ens w{w}")
# btc+eth only
P = pd.DataFrame({k:(E if k in ("btc","eth") else 0*E) for k in coins})*3
ev(P, "ens btc/eth only")
P = pd.DataFrame({k:(E if k not in ("btc","eth") else 0*E) for k in coins})*1.5
ev(P, "ens alts only")
