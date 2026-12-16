from lab import *
tg = ts_target([168,240,336,480,720])
wts = band_hold(tg,48,0.0)
xs = build([168,336,720],resid=True,reb=48)
xr = build([168,336,720],reb=48)
n1,t1 = sim(wts,start="2019-06-01"); n2,t2=sim(xs,start="2019-06-01"); n3,_=sim(xr,start="2019-06-01")
def yr(net,sc=1.0):
    return {y: round(float((1+net.loc[str(y)]*sc).prod()-1),3) for y in range(2020,2024)}
s1 = n1.loc["2020":].std(); s2=n2.loc["2020":].std()
print('ts', yr(n1,0.5)); print('xsres', yr(n2,0.5*s1/s2)); 
bl = (n1/s1 + n2/s2)/2*s1
print('blend', yr(bl,0.5), stats(bl.loc["2020":]), pysharpe(bl.loc["2020":]))
print('ts only', stats(n1.loc["2020":]), pysharpe(n1.loc["2020":]))
# gating: trailing 90d return of ts sleeve (unit-gross returns) > 0
for win in [30,60,90,180]:
    tr = n1.rolling(24*win).sum().shift(1)
    g = (tr>0).astype(float)*0.75+0.25
    ng = n1*g
    print('gate',win, stats(ng.loc["2020":]), pysharpe(ng.loc["2020":]))
