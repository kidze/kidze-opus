from lab import *
G = pickle.load(open("groups.pkl","rb"))
rows=[]
for (n,tf),(L,S) in G.items():
    for k in (0.0, 0.5, 1.0):
        P = pos_from(L,S,k); r = sim(P)
        a=stats(r,MA); b=stats(r,MB)
        ys=[np.prod(1+r[YR[y]])-1 for y in YR]
        rows.append(dict(ind=n,tf=tf,k=k,Acagr=a[0],Add=a[1],Acal=a[2],Bcagr=b[0],Bdd=b[1],Bcal=b[2],y20=ys[0],y21=ys[1],y22=ys[2],y23=ys[3]))
R=pd.DataFrame(rows); R.to_pickle("groups_res.pkl")
pd.set_option("display.width",250); pd.set_option("display.max_rows",500)
for k in (0.0,0.5,1.0):
    print("k=",k); print(R[R.k==k].sort_values("Acal",ascending=False).head(25).round(2).to_string())
