core = open("core.py").read().replace("@njit(cache=True)", "@njit")
F4 = ((5,30,1.1),(5,60,1.1),(10,30,1.0),(10,60,1.0))
DON = dict(kind="donchian", spans=(40,80,160), mratio=(0.5,0.75,1.0), filters=F4)
KEL = dict(kind="keltner", spans=(20,40,80,160), ks=(1.0,2.0), kx=1.0, filters=F4)
def parts(base, offs=(0,1,2,3)): return [dict(tf="4h", offset_h=o, **base) for o in offs]
def entry(fname, name, desc, plist):
    src = '"""%s"""\n' % desc + core + f'''

NAME = {name!r}
DESCRIPTION = {desc!r}
REBALANCE = "1D"
PARTS = {plist!r}

def make_weights(bars):
    ws = [make(bars, **p) for p in PARTS]
    w = sum(ws) / len(ws)
    return w.reindex(bars.index).fillna(0.0)
'''
    open(fname, "w").write(src)
entry("strategy_primary.py", "bo-expansion-blend",
 "Volatility-regime breakouts on 4h bars, six coins long/short: half Donchian-channel breakouts (lookbacks 40/80/160, exits at 0.5/0.75/1.0x channel), half Keltner-band breakouts (EMA 20-160, 1-2 ATR); entries only while short-term ATR is expanding vs medium-term ATR; averaged over four 4h grid phases; daily inverse-vol sizing with a portfolio vol cap.",
 parts(DON) + parts(KEL))
entry("strategy_alt1.py", "bo-donchian-expansion",
 "Donchian-channel breakouts (4h; lookbacks 40/80/160; exits at 0.5/0.75/1.0x channel) on six coins long/short, entered only while short-term ATR is expanding vs medium-term ATR; four grid phases averaged; daily inverse-vol sizing with portfolio vol cap.",
 parts(DON))
entry("strategy_alt2.py", "bo-keltner-expansion",
 "Keltner-band breakouts (4h; EMA 20-160 +/- 1-2 ATR, exit at EMA -/+ 1 ATR) on six coins long/short, entered only while short-term ATR is expanding vs medium-term ATR; four grid phases averaged; daily inverse-vol sizing with portfolio vol cap.",
 parts(KEL))
