from t30 import *
wp=T.phase_weights(bars,"B",sscale=0.5)
sp=scale_for_dd(wp,bars,end=E)
phs=(0,6,12,18)
def avg(fn):
    outs=[]
    for ph in phs:
        Dp,Cp,Hp,Lp=S.daily(bars,ph); outs.append(Dp.to_5m(fn(Cp,Hp,Lp).fillna(0.0)).fillna(0.0))
    w=outs[0]
    for o in outs[1:]: w=w+o
    return w/len(outs)
wr=avg(lambda C_,H_,L_: S.rel_trend(C_,H_,L_))
wm=avg(lambda C_,H_,L_: S.xs_mom(C_,10))
sr=scale_for_dd(wr,bars,end=E); sm=scale_for_dd(wm,bars,end=E)
def show(name,w):
    s=scale_for_dd(w,bars,end=E)
    m=backtest(w,bars,end=E,scale=s).metrics(); m3=backtest(w,bars,start=E,end=F,scale=s).metrics(); mf=backtest(w,bars,end=F,scale=scale_for_dd(w,bars,end=F)).metrics()
    print(f"{name:28s} 20-22 Cal {m['calmar']:.2f} Sh {m['sharpe']:.2f} | "+" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m['per_year'].items())+f" | fulldev Cal {mf['calmar']:.2f} 2023 {m3['total_return']:+.0%}",flush=True)
show("primary",wp)
for a in (0.15,0.3):
    show(f"primary + {a} rel_trend", wp*sp*(1-a)+wr*sr*a)
    show(f"primary + {a} xs_mom10", wp*sp*(1-a)+wm*sm*a)
