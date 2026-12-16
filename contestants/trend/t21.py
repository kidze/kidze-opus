from t20 import *
w=build(0)
s=scale_for_dd(w,bars,end=E)
FULL=pd.Timestamp("2024-01-01",tz="UTC")
print("scale",s)
print("per coin standalone (same scale), 2020-22 | 2023")
for c in bars.coins:
    wc=w.copy()
    for o in bars.coins:
        if o!=c: wc[o]=0.0
    m=backtest(wc,bars,end=E,scale=s).metrics(); m3=backtest(wc,bars,start=E,end=FULL,scale=s).metrics()
    print(f"{c:5s} CAGR {m['cagr']:+.1%} DD {m['max_dd']:.1%} | 2023 ret {m3['total_return']:+.1%} DD {m3['max_dd']:.1%}")
print("leave one out (rescaled to 20%)")
for c in bars.coins:
    wc=w.copy(); wc[c]=0.0
    s2=scale_for_dd(wc,bars,end=E)
    m=backtest(wc,bars,end=E,scale=s2).metrics()
    print(f"drop {c:5s} CAGR {m['cagr']:+.1%} Cal {m['calmar']:.2f}")
print("late fills 5min")
m=backtest(w.shift(1).fillna(0),bars,end=E,scale=s).metrics(); print("5m late", row if False else (m['cagr'],m['max_dd'],m['calmar']))
