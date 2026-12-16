import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
c = pd.read_parquet("h_close.parquet"); f = pd.read_parquet("h_fund.parquet")
lr = np.log(c); R = lr.diff().shift(-1); coins=list(c.columns)
def ev(P, label, cost=0.001):
    P = P.where(c.notna(),0).fillna(0)
    pnl = (P*R).sum(axis=1) - P.diff().abs().sum(axis=1)*cost
    pnl = pnl[pnl.index>="2020-01-01"]
    nav = np.exp(pnl.cumsum()); dd = (nav/nav.cummax()-1).min(); yrs=len(pnl)/8760; cagr=nav.iloc[-1]**(1/yrs)-1
    yr = pnl.groupby(pnl.index.year).sum().round(2).tolist()
    print(f"{label:34s} cagr {cagr:6.1%} dd {dd:6.1%} cal {cagr/-dd:5.2f} sh {pnl.mean()/pnl.std()*np.sqrt(8760):.2f} yr {yr} gross {P.abs().sum(axis=1).mean():.2f}")
# C: cross-sectional reversal: rank of past L-hour return, rebalance every H hours
for L in [4, 24, 72]:
    for Hh in [4, 24]:
        past = lr - lr.shift(L)
        dm = past.sub(past.mean(axis=1), axis=0)
        P = -dm.div(dm.abs().sum(axis=1), axis=0)
        P = P[(np.arange(len(P)) % Hh)==0].reindex(P.index).ffill()
        ev(P, f"XS reversal L{L} H{Hh}")
# B: funding contrarian, time-series per coin, daily
fz = f.rolling(24*3).mean()
for thr in [0.0001, 0.0002, 0.0003]:
    P = pd.DataFrame(np.where(fz>thr, -1.0, np.where(fz < 0, 1.0, 0.0)), index=f.index, columns=coins)/6
    P = P[(P.index.hour==0)].reindex(P.index).ffill()
    ev(P, f"funding contrarian thr {thr}")
# XS funding: long lowest funding, short highest
d = fz.sub(fz.mean(axis=1), axis=0); P = -np.sign(d)/6
P = P[(P.index.hour==0)].reindex(P.index).ffill(); ev(P, "XS funding")
# A: shock reversal: basket 4h move < -k sigma -> long next 24h
bk = lr.mean(axis=1); r4 = bk - bk.shift(4); sd = bk.diff().rolling(24*30).std()*2
for k in [2.5, 3.5]:
    for hold in [12, 24]:
        trig_dn = (r4 < -k*sd); trig_up = (r4 > k*sd)
        s = pd.Series(np.nan, index=bk.index); s[trig_dn]=1.0; s[trig_up]=-1.0
        cnt = s.notna().astype(int)
        s2 = s.ffill(limit=hold).fillna(0)
        P = pd.DataFrame({k_:s2 for k_ in coins})/6
        ev(P, f"shock rev k{k} hold{hold}")
        P = pd.DataFrame({k_:-s2 for k_ in coins})/6
        ev(P, f"shock MOM k{k} hold{hold}")
# TS momentum short breakout: 24h return sign, hold 24h (daily)
for L in [24, 72, 168]:
    s = np.sign(bk - bk.shift(L)); s = s[(s.index.hour==0)].reindex(s.index).ffill()
    ev(pd.DataFrame({k_:s for k_ in coins})/6, f"TS mom L{L} daily")
