exec(open("plat.py").read().split("rows=[]")[0])
EXT=("fng","fngch","vix","vixch","spx20","stab30","mvrv","cbp","cbp7","usd20")
def nz(P): return P.div(P.abs().rolling(365,min_periods=60).mean().mean(axis=1),axis=0)
Pa=nz(run()); Pb=nz(run(drop=EXT)); Pc=nz(run(drop=EXT+("fr","fr7","frx")))
rows=[]
for lab,P in [("a",Pa),("b",Pb),("c-candles",Pc),("avg ab",(Pa+Pb)/2),("avg abc",(Pa+Pb+Pc)/3)]:
    rows+=evalP(P,lab)
show(rows)
pd.to_pickle(dict(a=Pa,b=Pb,c=Pc),"preds_abc.pkl")
