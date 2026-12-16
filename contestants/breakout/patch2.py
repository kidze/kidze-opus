s = open("core.py").read()
s = s.replace("            for N in Ns:\n                acc += _chan(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), A[c].to_numpy(), int(N), max(1, int(N*mratio)), ok, oks)\n                cnt += 1",
"            for N in Ns:\n                for mr in mrs:\n                    acc += _chan(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), A[c].to_numpy(), int(N), max(1, int(N*mr)), ok, oks)\n                    cnt += 1")
s = s.replace("    flt = filters if filters else ((None, None, None),)", "    flt = filters if filters else ((None, None, None),)\n    mrs = tuple(mratio) if isinstance(mratio, (tuple, list)) else (mratio,)")
open("core.py","w").write(s)
