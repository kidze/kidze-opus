from lab import *
print("single lookback sign, sym / long-only / short0.5")
for L in (10,15,20,30,40,50,60,80,100,130,160,200,260):
    out=[]
    for ls,ss in ((1,1),(1,0),(1,0.5),(0,1)):
        m=ev(to_w(tsmom_w((L,),longscale=ls,shortscale=ss)))
        out.append(f"{m['calmar']:.2f}/{m['cagr']*100:.0f}%/{m['max_dd']*100:.0f}")
    print(L, out)
