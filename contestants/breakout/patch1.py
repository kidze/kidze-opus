s = open("core.py").read()
old_start = s.index("def directions(")
old_end = s.index("def sizing(")
new = '''def directions(bars, tf="4h", Ns=(40, 80, 160), mratio=0.5, filters=((10, 60, 1.0),), shorts=True):
    d = bars.resample(tf)
    A = _atr(d, 14)
    cache = {}
    def atr(n):
        if n not in cache: cache[n] = _atr(d, n)
        return cache[n]
    D = pd.DataFrame(0.0, index=d.index, columns=d.close.columns)
    flt = filters if filters else ((None, None, None),)
    for c in d.close.columns:
        acc = np.zeros(len(d.index)); cnt = 0
        for (fa, sl, thr) in flt:
            ok = (atr(fa)[c]/atr(sl)[c] > thr).fillna(False).to_numpy() if thr is not None else np.ones(len(d.index), bool)
            oks = ok if shorts else np.zeros(len(ok), bool)
            for N in Ns:
                acc += _chan(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), A[c].to_numpy(), int(N), max(1, int(N*mratio)), ok, oks)
                cnt += 1
        D[c] = acc/cnt
    return d, D

'''
s = s[:old_start] + new + s[old_end:]
s = s.replace('("Ns","mratio","a_fast","a_slow","thr","shorts")','("Ns","mratio","filters","shorts")')
open("core.py","w").write(s)
