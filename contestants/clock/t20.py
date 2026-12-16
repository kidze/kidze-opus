from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
cols=['ada','doge','xrp','sol']
Lp,Ln=12,10
z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[cols]; nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
m=np.asarray(LR.index.hour.isin([17,18,19,20,21,22]))
p=((np.sign(z)*nxt*1e4).where(z.abs()>1.0)[m]-20).loc[:'2022-12-31']
s=p.stack().dropna()
t=s.index.get_level_values(0)
print(s.groupby([t.dayofweek,t.year]).mean().unstack().round(0))
print(s.groupby([t.dayofweek,t.year]).size().unstack())
