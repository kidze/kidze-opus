from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
alts=['ada','doge','xrp','sol']
Lp,Ln=12,10
z=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[alts]; nxt=LR.rolling(Ln).sum().shift(-Ln)[alts]
m=np.asarray(LR.index.hour.isin([17,18,19,20,21,22]))
for thr in (0.5,1.0,1.5,2.0,2.5):
    p=((np.sign(z)*nxt)*1e4).where(z.abs()>thr)[m]
    print(thr,[ (y,round(np.nanmean(p.loc[str(y)].values),1),int(np.isfinite(p.loc[str(y)].values).sum())) for y in (2020,2021,2022,2023)])
# btc eth gross
z2=(LR.rolling(Lp).sum()/(vol*np.sqrt(Lp)))[['btc','eth']]; n2=LR.rolling(Ln).sum().shift(-Ln)[['btc','eth']]
p=((np.sign(z2)*n2)*1e4).where(z2.abs()>1.0)[m]
print('btc/eth',[ (y,round(np.nanmean(p.loc[str(y)].values),1)) for y in (2019,2020,2021,2022,2023)])
# vol level by year
print((LR[alts].groupby(LR.index.year).std()*1e4).round(0))
