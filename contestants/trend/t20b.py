from t20 import *
def trw(w, tag):
    s=scale_for_dd(w,bars,end=E)
    m=backtest(w,bars,end=E,scale=s).metrics(); m2=backtest(w,bars,end=E,scale=s,fee=0.002).metrics()
    py=" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m['per_year'].items())
    print(f"{tag:34s} CAGR {m['cagr']:+.1%} Cal {m['calmar']:.2f} Sh {m['sharpe']:.2f} tr/wk {m['trades_per_week']:.1f} 2xCal {m2['calmar']:.2f} | {py}", flush=True)
for mix in (0,0.25,0.5):
    trw(build(mix),f"btc mix {mix}")
