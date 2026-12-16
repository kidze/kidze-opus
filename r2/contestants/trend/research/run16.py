import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
exec(open("run15.py").read().split("for kw in KWS:")[0])
KWS = [dict(fs_cut=-0.00005), dict(fs_cut=0.00005), dict(fs_cut=0.0001), dict(fs_cut=0.0, short=0.75), dict(fs_cut=0.0, short=1.0), dict(fs_cut=0.0, fng_lo=25), dict(fs_cut=0.0, short=0.35)]
for kw in KWS:
    print(kw, fmt(ev(ens(**kw), reb="1D", full=True)), flush=True)
