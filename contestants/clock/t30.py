from h import *
import warnings; warnings.filterwarnings("ignore")
vol=LR.rolling(720).std()
cols=['ada','doge','xrp','sol']
Lp,Ln=12,10
r=LR.rolling(Lp).sum()[cols]; z=(r/(vol*np.sqrt(Lp)))[cols]; nxt=LR.rolling(Ln).sum().shift(-Ln)[cols]
m=np.asarray(LR.index.hour.isin([17,18,19,20,21,22]))&np.asarray(LR.index.dayofweek<5)
g=(np.sign(r)*nxt*1e4)[m]; rr=r[m].abs(); zz=z[m].abs()
yrs=g.index.year
def tab(cond,name):
    out=[]
    for y in (2020,2021,2022,2023):
        v=g[(yrs==y)][cond[(yrs==y)]].values
        out.append((round(np.nanmean(v),0),int(np.isfinite(v).sum())))
    print(name,out)
for a in (0.02,0.03,0.04,0.06,0.08): tab(rr>a,f"abs>{a}")
for t in (1.0,1.25,1.5,2.0): tab(zz>t,f"z>{t}")
tab((zz>1.25)&(rr>0.03),"z>1.25 & abs>3%")
tab((zz>1.25)&(rr<0.03),"z>1.25 & abs<3%")
