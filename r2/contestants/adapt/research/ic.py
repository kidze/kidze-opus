from lib import *
E=D["ext"]
F={}
for L in [1,3,7,14,30,60]: F[f"ret{L}"]=C.pct_change(L,fill_method=None)
vol=R.rolling(30).std()
F["vol30"]=vol
F["fr"]=FR
F["fr7"]=FR.rolling(7).mean()
F["fr_x"]=FR.sub(FR.mean(axis=1),axis=0)
F["xs_ret7"]=F["ret7"].sub(F["ret7"].mean(axis=1),axis=0)
F["xs_ret30"]=F["ret30"].sub(F["ret30"].mean(axis=1),axis=0)
def bc(s): return pd.DataFrame({c:s for c in C.columns})
F["fng"]=bc(E["fng"])
F["fng_ch7"]=bc(E["fng"].diff(7))
F["vix"]=bc(E["vix"]); F["vix_ch5"]=bc(E["vix"].pct_change(5,fill_method=None))
F["spx5"]=bc(E["spx"].pct_change(5,fill_method=None)); F["spx20"]=bc(E["spx"].pct_change(20,fill_method=None))
F["stab30"]=bc(E["stable_usd"].pct_change(30,fill_method=None)); F["stab7"]=bc(E["stable_usd"].pct_change(7,fill_method=None))
F["mvrv"]=bc(E["btc_mvrv"]); F["cbprem"]=bc(E["cb_btc"]/C["btc"]-1); F["cbprem7"]=bc((E["cb_btc"]/C["btc"]-1).rolling(7).mean())
F["usd20"]=bc(E["usd_broad"].pct_change(20,fill_method=None)); F["y10ch20"]=bc(E["ust10y"].diff(20))
F["btc7"]=bc(F["ret7"]["btc"]); F["btc30"]=bc(F["ret30"]["btc"])
F["dd60"]=C/C.rolling(60).max()-1
fwd1=R.shift(-1); fwd5=C.shift(-5)/C-1
out=[]
for k,f in F.items():
    row={"f":k}
    for y in range(2020,2026):
        s=str(y)
        a=f.loc[s].stack(); b=fwd1.loc[s].stack(); b5=fwd5.loc[s].stack()
        j=pd.concat([a,b,b5],axis=1).dropna()
        row[y]=round(j[0].corr(j[1],method="spearman"),3)
        row[f"{y}_5"]=round(j[0].corr(j[2],method="spearman"),3)
    out.append(row)
df=pd.DataFrame(out).set_index("f")
cols1=[y for y in range(2020,2026)]; cols5=[f"{y}_5" for y in range(2020,2026)]
df["m1"]=df[cols1].mean(axis=1).round(3); df["m5"]=df[cols5].mean(axis=1).round(3)
with pd.option_context("display.width",250): print(df[cols1+["m1"]].to_string()); print(df[cols5+["m5"]].to_string())
