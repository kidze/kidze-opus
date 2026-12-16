from lab import *
G = pickle.load(open("groups.pkl","rb"))
R = pd.read_pickle("groups_res.pkl")
import zoocore
keys=[x for x in zoocore.MEMBERS_ALL]
L=sum(G[x][0] for x in keys)/len(keys); S=sum(G[x][1] for x in keys)/len(keys)
base = pos_from(L,S,0.5)
rb = sim(base)
d1 = bars.resample("1D"); 
def dailyret(r):
    s=pd.Series(r,index=IDX); return (1+s).resample("1D").prod()-1
db = dailyret(rb)
# short-only ensemble leg
rs = sim(pos_from(0*L,S,1.0)); rl=sim(pos_from(L,0*S,0))
print(report(rl,"long leg"));print(report(rs,"short leg (S only)"))
pd.set_option("display.width",250)
rows=[]
for (n,tf),(l,s) in G.items():
    if (n,tf) in keys: continue
    for nm,P in (("L",pos_from(l,0*s,0)),("S",pos_from(0*l,s,1.0)),("LS",pos_from(l,s,1.0))):
        r=sim(P); a=stats(r,MA); b=stats(r,MB)
        ys=[np.prod(1+r[YR[y]])-1 for y in YR]
        c=np.corrcoef(dailyret(r)[db.index>="2020-03-01"], db[db.index>="2020-03-01"])[0,1]
        rows.append((n,tf,nm,a[0],a[1],a[2],b[0],ys[0],ys[1],ys[2],ys[3],c))
T=pd.DataFrame(rows,columns="ind tf leg Acagr Add Acal Bcagr y20 y21 y22 y23 corr".split())
print(T[(T.tf!="1h")].sort_values("Acal",ascending=False).head(25).round(2).to_string())
