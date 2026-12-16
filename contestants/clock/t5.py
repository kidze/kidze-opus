from h import *
vol = LR.rolling(720).std()
Lp,Ln,thr=12,10,1.0
prev=LR.rolling(Lp).sum(); nxt=LR.rolling(Ln).sum().shift(-Ln)
z=prev/(vol*np.sqrt(Lp))
rows=[]
for E in (20,21,22):
    m=np.asarray(LR.index.hour==E)
    zz=z[m]; nn=nxt[m]; sel=zz.abs()>thr
    p=((np.sign(zz)*nn)*1e4-20).where(sel)
    rows.append(p)
P=pd.concat(rows).sort_index()
P=P.loc[:pd.Timestamp('2022-12-31 23:59',tz='UTC')]
s=P.stack()
print("by coin"); print(s.groupby(level=1).agg(['mean','size']).round(1))
print("by weekday of entry (Mon=0)"); print(s.groupby(s.index.get_level_values(0).dayofweek).agg(['mean','size']).round(1))
print("by month"); print(s.groupby(s.index.get_level_values(0).month).agg(['mean','size']).round(1))
print("by half-year"); print(s.groupby([s.index.get_level_values(0).year, (s.index.get_level_values(0).month>6)]).agg(['mean','size']).round(1))
print("coin x year"); 
s2=s.copy(); y=s2.index.get_level_values(0).year
print(s2.groupby([s2.index.get_level_values(1), y]).mean().unstack().round(1))
print(s2.groupby([s2.index.get_level_values(1), y]).size().unstack())
