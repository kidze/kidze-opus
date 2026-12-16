import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus  # noqa
import time, json
import numpy as np, pandas as pd
from opus.data import load_dev
import zoolib as Z

FEE = float(sys.argv[1]) if len(sys.argv) > 1 else 0.001
OUT = sys.argv[2] if len(sys.argv) > 2 else "sweep1.csv"
bars = load_dev()
COINS = bars.coins
TFS = ["1h", "4h", "1D"]
data = {}
for tf in TFS:
    d = bars.resample(tf)
    data[tf] = d


def coin_arrays(d, coin):
    c = d.close[coin].to_numpy(float)
    f = int(np.argmax(~np.isnan(c)))
    arr = [getattr(d, k)[coin].to_numpy(float)[f:] for k in ("open", "high", "low", "close", "volume")]
    return f, arr


def per_year(idx, ret):
    out = {}
    for y in (2020, 2021, 2022, 2023):
        m = (idx.year == y)
        out[y] = float(np.prod(1 + ret[m]) - 1) if m.any() else np.nan
    return out


def eq_stats(ret, idx, a, b):
    m = (idx >= pd.Timestamp(a, tz="UTC")) & (idx < pd.Timestamp(b, tz="UTC"))
    r = ret[m]
    if len(r) < 10:
        return np.nan, np.nan, np.nan
    eq = np.cumprod(1 + r)
    yrs = (idx[m][-1] - idx[m][0]).total_seconds() / (365.25 * 86400)
    tot = eq[-1]
    cagr = tot ** (1 / yrs) - 1 if tot > 0 else -1
    dd = (eq / np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:] - 1).min()
    return cagr, dd, (cagr / abs(dd) if dd < 0 else np.nan)


rows = []
t0 = time.time()
for tf in TFS:
    d = data[tf]
    idx = d.index
    arrs = {c: coin_arrays(d, c) for c in COINS}
    bpw = 7 * 24 * 3600 / pd.Timedelta(tf).total_seconds()
    for name in Z.REG:
        for ci, p in enumerate(Z.cells(name)):
            fn = Z.REG[name][0]
            states = {}
            for c in COINS:
                f, (o, h, l, cl, v) = arrs[c]
                try:
                    s = fn(o, h, l, cl, v, **p)
                except Exception as e:
                    print("ERR", name, p, c, e, flush=True)
                    s = np.zeros(len(cl))
                s = np.nan_to_num(s)
                full = np.zeros(len(idx)); full[f:] = s
                states[c] = full
            for mode in ("ls", "lo"):
                R = np.full((len(idx), len(COINS)), np.nan)
                ntr = 0
                for j, c in enumerate(COINS):
                    f, (o, h, l, cl, v) = arrs[c]
                    s = states[c][f:]
                    if mode == "lo":
                        s = np.maximum(s, 0)
                    r = Z.sim_coin(s, cl, FEE)
                    R[f:, j] = r
                    ntr += np.abs(np.diff(s)).sum() / 2
                port = np.nanmean(R, axis=1)
                port = np.nan_to_num(port)
                A = eq_stats(port, idx, "2020-01-01", "2023-01-01")
                B = eq_stats(port, idx, "2023-01-01", "2024-01-01")
                py = per_year(idx, port)
                # coins positive over 2020-22
                mA = (idx >= pd.Timestamp("2020-01-01", tz="UTC")) & (idx < pd.Timestamp("2023-01-01", tz="UTC"))
                cp = int(sum(np.nansum(np.log1p(np.nan_to_num(R[mA, j]))) > 0 for j in range(len(COINS))))
                yrsA = 3.0
                rows.append(dict(ind=name, tf=tf, mode=mode, cell=ci, params=json.dumps(p),
                                 A_cagr=A[0], A_dd=A[1], A_cal=A[2], B_cagr=B[0], B_dd=B[1], B_cal=B[2],
                                 y2020=py[2020], y2021=py[2021], y2022=py[2022], y2023=py[2023],
                                 coins_pos=cp, trades_wk_coin=ntr / len(COINS) / (len(idx) / bpw)))
    print(tf, "done", time.time() - t0, flush=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
pd.DataFrame(rows).to_csv(OUT, index=False)
print("finished", time.time() - t0)
