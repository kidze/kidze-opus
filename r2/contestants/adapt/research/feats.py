from lib import *
E=D["ext"]
def bc(s): return pd.DataFrame({c:s for c in C.columns})
def tz(df, n=365):  # past-only rolling zscore
    m=df.rolling(n,min_periods=120).mean(); s=df.rolling(n,min_periods=120).std()
    return (df-m)/s
vol=R.rolling(30,min_periods=10).std()
def build():
    F={}
    for L in [1,3,7,14,30,60]: F[f"ret{L}"]=C.pct_change(L,fill_method=None)/(vol*np.sqrt(L))
    F["vol"]=tz(np.log(vol))
    F["fr"]=FR*1e4; F["fr7"]=FR.rolling(7).mean()*1e4
    F["frx"]=F["fr"].sub(F["fr"].mean(axis=1),axis=0)
    F["fng"]=bc(E["fng"]/50-1); F["fngch"]=bc(E["fng"].diff(7)/20)
    F["vix"]=bc(tz(np.log(E["vix"]))); F["vixch"]=bc(np.log(E["vix"]).diff(5)*5)
    F["spx20"]=bc(E["spx"].pct_change(20,fill_method=None)*10)
    F["stab30"]=bc(tz(E["stable_usd"].pct_change(30,fill_method=None)))
    F["mvrv"]=bc(tz(E["btc_mvrv"]))
    cp=(E["cb_btc"]/C["btc"]-1)*1e3
    F["cbp"]=bc(cp.clip(-5,5)); F["cbp7"]=bc(cp.rolling(7).mean().clip(-5,5))
    F["usd20"]=bc(E["usd_broad"].pct_change(20,fill_method=None)*50)
    F["btc7"]=bc(F["ret7"]["btc"]); F["btc30"]=bc(F["ret30"]["btc"])
    F["xs7"]=F["ret7"].sub(F["ret7"].mean(axis=1),axis=0)
    F["xs30"]=F["ret30"].sub(F["ret30"].mean(axis=1),axis=0)
    F["dd60"]=C/C.rolling(60).max()-1
    return F
F=build()
