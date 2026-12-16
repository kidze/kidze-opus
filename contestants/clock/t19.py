from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
T1=pd.Timestamp('2022-12-31 23:59',tz='UTC')
cols=['ada','doge','xrp','sol']
Lp,Ln,thr=2,4,4.0
z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[cols]; nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
p=(-np.sign(z)*nxt*1e4).where(z.abs()>thr).loc[:T1]-20
s=p.stack().dropna()   # (time,coin)
h=s.index.get_level_values(0).hour
sess=pd.cut(h,[-1,6,12,20,23],labels=['asia0-6','eu7-12','us13-20','late21-23'])
y=s.index.get_level_values(0).year
print(s.groupby([sess,y]).agg(['mean','size']).unstack().round(1))
# reversal by direction: after up shock vs down shock
zs=z.stack().reindex(s.index)
print(s.groupby([np.sign(zs),y]).mean().unstack().round(1))
print(s.groupby([s.index.get_level_values(1),y]).agg(['mean','size']).unstack().round(1))
