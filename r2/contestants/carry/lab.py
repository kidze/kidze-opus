import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
B = load_dev()
D = B.resample("1D")
C = D.close
R = C.pct_change(fill_method=None)
FR = B.funding_rate.resample("1D").mean()   # mean last-settled rate during day
FCOST = (FR*3)                               # funding paid by a long during that day
FRK = D.funding_rate                         # known at day close
EXT = D.ext
def sim(pos, fee=0.001, start="2020-01-01", lag=1):
    pos = pos.reindex(C.index).fillna(0.0)
    p = pos.shift(lag).fillna(0.0)
    # drift ignored: assume daily rebalance to target
    gross = (p*R.fillna(0)).sum(1) - (p*FCOST.fillna(0)).sum(1)
    turn = pos.diff().abs().sum(1).shift(lag).fillna(0)
    r = gross - fee*turn
    r = r[r.index >= start]
    return r
def stats(r, label=""):
    nav=(1+r).cumprod(); dd=(nav/nav.cummax()-1).min()
    yrs=len(r)/365.25; cagr=nav.iloc[-1]**(1/yrs)-1
    out={"cagr":cagr,"dd":dd,"cal":cagr/abs(dd) if dd<0 else np.nan,"sh":r.mean()/r.std()*np.sqrt(365)}
    return out
def report(pos, name, fee=0.001, **kw):
    r = sim(pos, fee=fee, **kw)
    s=stats(r); s2=stats(r[r.index>="2024-01-01"]); s3=stats(sim(pos,fee=2*fee)); s4=stats(r[r.index>="2025-01-01"])
    yr = r.groupby(r.index.year).apply(lambda x:(1+x).prod()-1)
    # scale to 20% dd approx: calmar invariant-ish
    print(f"{name:40s} Sh {s['sh']:.2f} Cal {s['cal']:.2f} | 24+ Sh {s2['sh']:.2f} Cal {s2['cal']:.2f} | 25 Sh {s4['sh']:.2f} | 2x Sh {s3['sh']:.2f} | yrs "+" ".join(f"{v:+.0%}" for v in yr.values) + f" | turn/d {pos.diff().abs().sum(1).mean():.3f} gross {pos.abs().sum(1).mean():.2f}", flush=True)
    return r
