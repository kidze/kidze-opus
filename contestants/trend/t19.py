from t17 import *
import b4h
def trw(w, tag):
    s=scale_for_dd(w,bars,end=E)
    m=backtest(w,bars,end=E,scale=s).metrics(); m2=backtest(w,bars,end=E,scale=s,fee=0.002).metrics()
    py=" ".join(f"{k[2:]}:{v:+.0%}" for k,v in m['per_year'].items())
    print(f"{tag:34s} CAGR {m['cagr']:+.1%} Cal {m['calmar']:.2f} Sh {m['sharpe']:.2f} tr/wk {m['trades_per_week']:.1f} 2xCal {m2['calmar']:.2f} | {py}", flush=True)
for htf in ("24h","12h","4h"):
    offs = (0,6,12,18) if htf=="24h" else ((0,6) if htf=="12h" else (0,2))
    trw(b4h.chan4(bars,htf=htf,offs_h=offs),f"chan {htf}")
