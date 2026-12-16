import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
H = pd.read_pickle("hourly.pkl"); C = H["close"]; E = H["ext"].ffill(); FR = H["fr"].fillna(0)
R = C.pct_change(fill_method=None).shift(-1).fillna(0)
START = pd.Timestamp("2020-01-01", tz="UTC")
def sim(w, s=1.0, fee=0.001, lag=0):
    w = (w.reindex(C.index).fillna(0) * s)
    if lag: w = w.shift(lag).fillna(0)
    w = w[w.index >= START]; r = R.reindex(w.index); f = FR.reindex(w.index) / 8
    pnl = (w * r).sum(1) - (w * f).sum(1) - fee * w.diff().abs().fillna(w.abs()).sum(1)
    return (1 + pnl).cumprod()
def mdd(n): return float((n / n.cummax() - 1).min())
def cal(n, st=None):
    if st: n = n[n.index >= pd.Timestamp(st, tz="UTC")]; n = n / n.iloc[0]
    y = (n.index[-1] - n.index[0]).days / 365.25; c = n.iloc[-1] ** (1 / y) - 1; return c, mdd(n), c / -mdd(n)
def size(w):
    lo, hi = 0, 5 / max(w.abs().sum(1).max(), 1e-9)
    if mdd(sim(w, hi)) > -0.2: return hi
    for _ in range(30):
        m = (lo + hi) / 2
        if mdd(sim(w, m)) > -0.2: lo = m
        else: hi = m
    return lo
def rep(w, name):
    s = size(w); n = sim(w, s); c = cal(n)
    yr = n.resample("YE").last().pct_change(); yr.iloc[0] = n.resample("YE").last().iloc[0] - 1
    tpw = (w.reindex(C.index).fillna(0).diff().abs().sum(1) > 1e-9)[C.index >= START].sum() / (len(n) / 168)
    print(name, f"s={s:.2f} cagr={c[0]:.3f} cal={c[2]:.2f} rec={cal(n,'2024-01-01')[2]:.2f} 2x={cal(sim(w,s,0.002))[2]:.2f} lag1h={cal(sim(w,s,lag=1))[2]:.2f} tpw={tpw:.1f}", " ".join(f"{v:+.0%}" for v in yr.values))
for zn in (72, 168, 336):
    out = {}
    for coin, cb in (("btc", "cb_btc"), ("eth", "cb_eth")):
        p = E[cb] / C[coin] - 1
        p = p.rolling(4).mean()
        out[coin] = (p - p.rolling(zn).mean()) / p.rolling(zn).std()
    z = pd.DataFrame(out)
    for upd in ("4h", "24h"):
        zz = z[(z.index.hour % int(upd[:-1]) == 0) if upd == "4h" else (z.index.hour == 0)].reindex(C.index).ffill()
        for mode in ("ls", "long"):
            w = (zz / 2).clip(-1, 1).round(1)
            if mode == "long": w = w.clip(0, None)
            w = w.reindex(columns=C.columns).fillna(0) / 2
            rep(w, f"z{zn} upd{upd} {mode} btc+eth")
            # btc premium z driving all coins
            wa = pd.DataFrame({c: w["btc"] * 2 / 6 for c in C.columns}).where(C.notna(), 0)
            rep(wa, f"z{zn} upd{upd} {mode} all-by-btcz")
