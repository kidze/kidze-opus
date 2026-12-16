from lib import *
from numba import njit
bars=load_dev()
h=bars.resample("1h")
lc=np.log(h.close)
@njit
def sm(z, thr_in, thr_out, tmax):
    n=len(z); pos=np.zeros(n); p=0; eb=0
    for t in range(n):
        zt=z[t]
        if zt!=zt: pos[t]=0; p=0; continue
        if p!=0:
            if (p==1 and zt>=-thr_out) or (p==-1 and zt<=thr_out) or t-eb>=tmax:
                p=0
        if p==0:
            if zt< -thr_in: p=1; eb=t     # spread low -> long alt short btc
            elif zt> thr_in: p=-1; eb=t
        pos[t]=p
    return pos
res=[]
for win in [72,168,336]:
  for thr in [2.0,3.0]:
    for tmax in [48,168]:
      W=pd.DataFrame(0.0,index=h.index,columns=bars.coins)
      for c in ["eth","sol","xrp","ada","doge"]:
        sp=lc[c]-lc["btc"]
        z=((sp-sp.rolling(win).mean())/sp.rolling(win).std()).to_numpy(float)
        p=sm(z,thr,0.5,tmax)
        W[c]+=0.2*p; W["btc"]-=0.2*p
      w5=h.to_5m(W)
      w5=w5.reindex(bars.index).fillna(0.0)
      s,r,m=scored(w5,bars,start="2020-01-01",end="2024-01-01",verbose=False)
      print(win,thr,tmax,f"calmar={m['calmar']:.2f} cagr={m['cagr']*100:.0f} tr/wk={m['trades_per_week']:.1f} avg={m['avg_trade_ret']*1e4:.0f}bp",{k:round(v*100) for k,v in m['per_year'].items()})
