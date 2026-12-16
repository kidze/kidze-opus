import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from opus.data import load_dev
bars = load_dev(); h = bars.resample("1h")
C = h.close; E = h.ext
out = {"close": C, "ext": E[["cb_btc", "cb_eth", "vix", "fng"]], "fr": h.funding_rate}
pd.to_pickle(out, "hourly.pkl")
for coin, cb in (("btc", "cb_btc"), ("eth", "cb_eth")):
    p = (E[cb] / C[coin] - 1)
    print(coin, p.describe())
    for zn in (24, 168):
        z = (p - p.rolling(zn).mean()) / p.rolling(zn).std()
        for fh in (1, 4, 24, 72):
            fwd = C[coin].shift(-fh) / C[coin] - 1
            df = pd.DataFrame({"z": z, "lvl": p, "f": fwd}).dropna()
            ic = df.groupby(df.index.year).apply(lambda g: g["z"].corr(g["f"], method="spearman"))
            icl = df.groupby(df.index.year).apply(lambda g: g["lvl"].corr(g["f"], method="spearman"))
            print(coin, zn, fh, "z IC:", " ".join(f"{v:+.3f}" for v in ic.values), "| lvl IC:", " ".join(f"{v:+.3f}" for v in icl.values))
