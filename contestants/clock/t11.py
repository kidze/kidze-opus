from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
alts=['ada','doge','xrp','sol']
Lp,Ln=12,10
z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[alts]; nxt=LR.rolling(Ln).sum().shift(-Ln)[alts]
m=np.asarray(LR.index.hour.isin([17,18,19,20,21,22]))
p=((np.sign(z)*nxt)*1e4).where(z.abs()>1.0)[m]
g=p.groupby([p.index.year,(p.index.month-1)//3]).agg(lambda d: np.nanmean(d.values))
print(g.round(1).unstack(0) if False else p.groupby([p.index.year,(p.index.month-1)//3]).apply(lambda d: pd.Series({'gross':np.nanmean(d.values),'n':np.isfinite(d.values).sum()})).unstack().round(1))
print("by coin 2023 gross"); q=p.loc['2023']; print(q.mean().round(1))
