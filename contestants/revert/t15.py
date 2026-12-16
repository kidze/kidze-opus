from lib import *
from lib import _port_sm
bars=load_dev()
Ls=(6,12,24,48,72)
Zc = zscores2(bars,Ls)
Zs,R,sg=Zc
d1=bars.resample("1D")
ALT=("sol","xrp","ada","doge")
def trendmask(span, thr):
    t=np.log(d1.close/d1.close.rolling(span).mean())
    return d1.to_5m(t).to_numpy(float)
for span in [50,100]:
  tm=trendmask(span,0)
  for tthr in [0.1,0.25]:
    for L,thr,D,T in [(12,3,0.04,24),(24,3,0.05,36),(48,3,0.06,36),(24,3.5,0.06,36)]:
        i=Ls.index(L)
        Z=np.where((R[i]<=-D)&(tm>tthr),Zs[i],np.nan)
        for j,c in enumerate(bars.coins):
            if c not in ALT: Z[:,j]=np.nan
        W=_port_sm(Z,bars.close.to_numpy(float),sg,bars.valid.to_numpy(bool),thr,T,0.,0.,T,0.4,0.,L,1.2,6,1.0)
        w=pd.DataFrame(W,index=bars.index,columns=bars.coins)
        scored(w,bars,tag=f"trend sma{span}>{tthr} L{L} thr{thr} D{D} T{T}")
