from lib import *
ma = lambda s, n: s.rolling(n).mean()
# baselines
bh = C.notna().astype(float).div(C.notna().sum(1), axis=0)
report(bh, "EW buyhold")
for n in (20, 50, 100, 200):
    tr = (C > ma(C, n)).astype(float).where(C.notna())
    report(tr.div(6), f"trend long/flat SMA{n}")
for n in (50, 100):
    tr = np.sign(C / ma(C, n) - 1)
    report(tr.div(6), f"trend L/S SMA{n}")
