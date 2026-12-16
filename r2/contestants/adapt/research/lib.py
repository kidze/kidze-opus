import numpy as np, pandas as pd
D=pd.read_pickle("htf_1D.pkl")
C=D["close"]; R=C.pct_change(fill_method=None)
FR=D["fr"]
def sim(w, fee=0.001, start="2020-01-01", end=None, lag=1, target_dd=0.20):
    w=w.reindex(C.index).fillna(0.0)
    wp=w.shift(lag).fillna(0.0)   # position held over day t (decided at close of t-1)
    turn=(w-w.shift(1)).abs().sum(axis=1).shift(lag-1 if lag>0 else 0).fillna(0)
    fund=(wp*FR.shift(1).fillna(0)*3).sum(axis=1)
    r=(wp*R.fillna(0)).sum(axis=1)-fee*turn-fund
    r=r.loc[start:end]
    return r
def stats(r, label=""):
    # scale so maxDD=20% on compounded nav, over full window
    def mdd(rr,s):
        nav=(1+s*rr).cumprod(); return (nav/nav.cummax()-1).min()
    lo,hi=0.0,20.0
    for _ in range(40):
        m=(lo+hi)/2
        if mdd(r,m)<-0.2: hi=m
        else: lo=m
    s=lo
    def cal(rr):
        nav=(1+s*rr).cumprod(); yrs=len(rr)/365.25
        cagr=nav.iloc[-1]**(1/yrs)-1; dd=(nav/nav.cummax()-1).min()
        return cagr, dd, cagr/abs(dd) if dd<0 else np.inf
    cg,dd,cl=cal(r); _,_,c24=cal(r.loc["2024":]); _,_,c25=cal(r.loc["2025":])
    yrs={y:float((1+s*r.loc[str(y)]).prod()-1) for y in range(2020,2026) if str(y) in r.index.year.astype(str)}
    sh=r.mean()/r.std()*np.sqrt(365)
    return dict(lab=label,scale=round(s,2),cagr=round(cg,3),cal=round(cl,2),c24=round(c24,2),c25=round(c25,2),sh=round(sh,2),
                yrs=" ".join(f"{v:+.0%}" for v in yrs.values()))
def show(rows):
    df=pd.DataFrame(rows); 
    with pd.option_context("display.width",250,"display.max_columns",20,"display.max_rows",200): print(df.to_string(index=False))
