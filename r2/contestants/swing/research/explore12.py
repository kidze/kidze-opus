import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
c = pd.read_parquet("h_close.parquet"); ext = pd.read_parquet("h_ext.parquet")
lr = np.log(c); bk = lr.mean(axis=1)
D = pd.DataFrame({"bk":bk, "st":np.log(ext.stable_usd), "b":lr.btc})[lambda d: d.index.hour==23]
D = D[D.index>="2020-01-01"]
for k in [1,3,7]:
    D[f"ds{k}"] = D.st - D.st.shift(k)
    D[f"dsz{k}"] = (D[f"ds{k}"] - D[f"ds{k}"].rolling(90).mean())/D[f"ds{k}"].rolling(90).std()
for hz in [1,3,7]:
    D[f"f{hz}"] = D.bk.shift(-hz)-D.bk
for k in [1,3,7]:
    for hz in [1,3,7]:
        x = D[[f"dsz{k}", f"f{hz}"]].dropna()
        ic = x.groupby(x.index.year).apply(lambda d: d.iloc[:,0].corr(d.iloc[:,1]))
        print(f"stable dz{k} -> f{hz}", ic.round(2).tolist())
