from lab import *
L=[168,336,720]
S={}
S['ts']=band_hold(ts_target(L),24,0.0)
S['xsres']=build(L,resid=True,reb=24)
S['xsraw']=build(L,reb=24)
S['xsraw_inv']=build(L,invvol=True,reb=24)
nets={}
for k,w in S.items(): nets[k]=rep(w,k)[0] if False else None
R={}
for k,w in S.items():
    n,_=sim(w); R[k]=n
df=pd.DataFrame(R)
print(df.corr().round(2))
# daily corr
print(df.resample('1D').sum().corr().round(2))
for combo in [('ts','xsres'),('ts','xsraw'),('ts','xsraw_inv'),('ts','xsres','xsraw')]:
    # equal-risk blend of returns
    net = sum(df[c]/df[c].std() for c in combo)/len(combo)*df['ts'].std()
    st=stats(net)
    print(combo, st, pysharpe(net))
