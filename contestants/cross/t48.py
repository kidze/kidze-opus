from lab import *
from numba import njit
alts=["eth","sol","xrp","ada","doge"]
@njit
def donch(x, N, M):
    T,K = x.shape
    out = np.zeros((T,K)); st=np.zeros(K)
    for k in range(K):
        s=0.0
        for t in range(T):
            if t>=N and x[t,k]==x[t,k]:
                hi = -1e18; lo=1e18; 
                for j in range(t-N, t):   # prior N bars (excl current)
                    v=x[j,k]
                    if v==v:
                        if v>hi: hi=v
                        if v<lo: lo=v
                hi2=-1e18; lo2=1e18
                for j in range(t-M, t):
                    v=x[j,k]
                    if v==v:
                        if v>hi2: hi2=v
                        if v<lo2: lo2=v
                if x[t,k]>hi: s=1.0
                elif x[t,k]<lo: s=-1.0
                elif s>0 and x[t,k]<lo2: s=0.0
                elif s<0 and x[t,k]>hi2: s=0.0
            out[t,k]=s
    return out
res = (R1[alts].sub(BETA[alts].mul(R1["btc"],axis=0))).fillna(0.0)
cum = res.cumsum().where(LIST[alts])
X = cum.to_numpy(dtype=float)
for N,M in [(240,120),(480,240),(720,360),(720,240),(1080,360),(336,168)]:
    S = pd.DataFrame(donch(X,N,M),index=cum.index,columns=alts)
    n = S.abs().sum(axis=1)*0+LIST[alts].sum(axis=1)
    tgt = S.div(n.clip(lower=2),axis=0); tgt["btc"]=np.nan; tgt=beta_neutral(tgt.fillna(0.0))
    w = band_hold(tgt,24,0.0)
    net,turn=sim(w); st=stats(net,turn)
    print(N,M,'Sh',gsh(net),'cal',st['calmar'],'turn',st['turn_yr'],pysharpe(net))
print('---- ensemble')
Ss=[]
for N,M in [(240,120),(336,168),(480,240),(720,360)]:
    Ss.append(pd.DataFrame(donch(X,N,M),index=cum.index,columns=alts))
S = sum(Ss)/len(Ss)
n = LIST[alts].sum(axis=1)
tgt = S.div(n.clip(lower=2),axis=0); tgt["btc"]=np.nan; tgt=beta_neutral(tgt.fillna(0.0))
wD = sum(band_hold_ph(tgt,48,0.0,p) for p in (0,12,24,36))/4
nD,tD = sim(wD); print('donch ens', stats(nD,tD), pysharpe(nD))
wT = sum(band_hold_ph(ts_target([168,240,336,480,720]),48,0.0,p) for p in (0,12,24,36))/4
nT,tT = sim(wT); print('ts', stats(nT,tT), pysharpe(nT))
print('corr', pd.concat([nD,nT],axis=1).corr().iloc[0,1])
for a in [0.5]:
    nb = a*nD/nD.std()+(1-a)*nT/nT.std(); print('blend', stats(nb), pysharpe(nb))
