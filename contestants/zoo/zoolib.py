"""Indicator zoo: classic free indicators in numba/numpy, each returns a state array in {-1,0,+1}
(decided at the close of each bar, using only bars <= that bar)."""
import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus  # noqa
import numpy as np
from numba import njit

NAN = np.nan


# ------------------------------------------------------------------ primitives
@njit(cache=True)
def _fv(x):
    for i in range(len(x)):
        if x[i] == x[i]:
            return i
    return len(x)


@njit(cache=True)
def sma(x, n):
    out = np.full(len(x), NAN)
    f = _fv(x)
    s = 0.0
    for i in range(f, len(x)):
        s += x[i]
        if i - f >= n:
            s -= x[i - n]
        if i - f >= n - 1:
            out[i] = s / n
    return out


@njit(cache=True)
def ema(x, n):
    out = np.full(len(x), NAN)
    f = _fv(x)
    if len(x) - f < n:
        return out
    a = 2.0 / (n + 1.0)
    s = 0.0
    for i in range(f, f + n):
        s += x[i]
    out[f + n - 1] = s / n
    for i in range(f + n, len(x)):
        out[i] = out[i - 1] + a * (x[i] - out[i - 1])
    return out


@njit(cache=True)
def rma(x, n):
    out = np.full(len(x), NAN)
    f = _fv(x)
    if len(x) - f < n:
        return out
    s = 0.0
    for i in range(f, f + n):
        s += x[i]
    out[f + n - 1] = s / n
    for i in range(f + n, len(x)):
        out[i] = out[i - 1] + (x[i] - out[i - 1]) / n
    return out


@njit(cache=True)
def wma(x, n):
    out = np.full(len(x), NAN)
    f = _fv(x)
    den = n * (n + 1) / 2.0
    for i in range(f + n - 1, len(x)):
        s = 0.0
        for j in range(n):
            s += x[i - n + 1 + j] * (j + 1)
        out[i] = s / den
    return out


@njit(cache=True)
def hh(x, n):
    out = np.full(len(x), NAN)
    f = _fv(x)
    for i in range(f + n - 1, len(x)):
        m = x[i]
        for j in range(1, n):
            if x[i - j] > m:
                m = x[i - j]
        out[i] = m
    return out


@njit(cache=True)
def ll(x, n):
    out = np.full(len(x), NAN)
    f = _fv(x)
    for i in range(f + n - 1, len(x)):
        m = x[i]
        for j in range(1, n):
            if x[i - j] < m:
                m = x[i - j]
        out[i] = m
    return out


@njit(cache=True)
def stdev(x, n):
    out = np.full(len(x), NAN)
    f = _fv(x)
    for i in range(f + n - 1, len(x)):
        m = 0.0
        for j in range(n):
            m += x[i - j]
        m /= n
        s = 0.0
        for j in range(n):
            s += (x[i - j] - m) ** 2
        out[i] = np.sqrt(s / n)
    return out


@njit(cache=True)
def tr_(h, l, c):
    out = np.empty(len(c))
    out[0] = h[0] - l[0]
    for i in range(1, len(c)):
        out[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    return out


@njit(cache=True)
def atr(h, l, c, n):
    return rma(tr_(h, l, c), n)


@njit(cache=True)
def rsi(c, n):
    m = len(c)
    up = np.zeros(m)
    dn = np.zeros(m)
    for i in range(1, m):
        d = c[i] - c[i - 1]
        if d > 0:
            up[i] = d
        else:
            dn[i] = -d
    up[0] = NAN
    dn[0] = NAN
    a = rma(up, n)
    b = rma(dn, n)
    out = np.full(m, NAN)
    for i in range(m):
        if a[i] == a[i]:
            if b[i] == 0:
                out[i] = 100.0
            else:
                out[i] = 100.0 - 100.0 / (1.0 + a[i] / b[i])
    return out


@njit(cache=True)
def shift(x, k):
    out = np.full(len(x), NAN)
    for i in range(k, len(x)):
        out[i] = x[i - k]
    return out


@njit(cache=True)
def linreg_end(y, n):
    out = np.full(len(y), NAN)
    f = _fv(y)
    xm = (n - 1) / 2.0
    sxx = 0.0
    for j in range(n):
        sxx += (j - xm) ** 2
    for i in range(f + n - 1, len(y)):
        ym = 0.0
        for j in range(n):
            ym += y[i - n + 1 + j]
        ym /= n
        sxy = 0.0
        for j in range(n):
            sxy += (j - xm) * (y[i - n + 1 + j] - ym)
        b = sxy / sxx
        out[i] = ym + b * (n - 1 - xm)
    return out


@njit(cache=True)
def hold(le, lx, se, sx):
    """Position state machine. Entries take priority over exits; opposite entry flips."""
    n = len(le)
    st = np.zeros(n)
    s = 0.0
    for i in range(n):
        if le[i] and not se[i]:
            s = 1.0
        elif se[i] and not le[i]:
            s = -1.0
        elif s > 0 and lx[i]:
            s = 0.0
        elif s < 0 and sx[i]:
            s = 0.0
        st[i] = s
    return st


@njit(cache=True)
def _cross_up(a, b):
    n = len(a)
    out = np.zeros(n, np.bool_)
    for i in range(1, n):
        if a[i] == a[i] and b[i] == b[i] and a[i - 1] == a[i - 1] and b[i - 1] == b[i - 1]:
            out[i] = a[i] > b[i] and a[i - 1] <= b[i - 1]
    return out


def cross_up(a, b):
    b = np.broadcast_to(np.asarray(b, float), a.shape).copy() if np.ndim(b) == 0 else b
    return _cross_up(a, b)


def cross_dn(a, b):
    a_ = np.asarray(a, float)
    b_ = np.broadcast_to(np.asarray(b, float), a_.shape).copy() if np.ndim(b) == 0 else b
    return _cross_up(b_, a_)


def gt(a, b):
    return np.where(np.isnan(a) | np.isnan(b), False, a > b)


def lt(a, b):
    return np.where(np.isnan(a) | np.isnan(b), False, a < b)


def _blank(c):
    return np.zeros(len(c), np.bool_)


def _sign_state(x, thr=0.0):
    """+1 if x>thr, -1 if x<-thr, hold in between; NaN -> 0 until first sign."""
    n = len(x)
    st = np.zeros(n)
    s = 0.0
    for i in range(n):
        if x[i] == x[i]:
            if x[i] > thr:
                s = 1.0
            elif x[i] < -thr:
                s = -1.0
        st[i] = s if x[i] == x[i] else 0.0
    return st


# ------------------------------------------------------------------ indicators
@njit(cache=True)
def _supertrend(h, l, c, n, m):
    a = atr(h, l, c, n)
    N = len(c)
    up = np.full(N, NAN)
    dn = np.full(N, NAN)
    st = np.zeros(N)
    tr = 1.0
    for i in range(N):
        if a[i] != a[i]:
            continue
        hl2 = (h[i] + l[i]) / 2
        u = hl2 - m * a[i]
        d = hl2 + m * a[i]
        if i > 0 and up[i - 1] == up[i - 1]:
            if c[i - 1] > up[i - 1]:
                u = max(u, up[i - 1])
            if c[i - 1] < dn[i - 1]:
                d = min(d, dn[i - 1])
            if tr == -1 and c[i] > dn[i - 1]:
                tr = 1.0
            elif tr == 1 and c[i] < up[i - 1]:
                tr = -1.0
        up[i] = u
        dn[i] = d
        st[i] = tr
    return st


def supertrend(o, h, l, c, v, n=10, m=3.0):
    return _supertrend(h, l, c, int(n), float(m))


def ichimoku(o, h, l, c, v, t=9, k=26, sb=52):
    ten = (hh(h, t) + ll(l, t)) / 2
    kij = (hh(h, k) + ll(l, k)) / 2
    sa = shift((ten + kij) / 2, k)
    sbb = shift((hh(h, sb) + ll(l, sb)) / 2, k)
    top = np.fmax(sa, sbb)
    bot = np.fmin(sa, sbb)
    ok = ~(np.isnan(top) | np.isnan(bot))
    le = ok & (c > top) & (ten > kij)
    se = ok & (c < bot) & (ten < kij)
    lx = ok & (c < kij)
    sx = ok & (c > kij)
    return hold(le, lx, se, sx)


def squeeze(o, h, l, c, v, n=20, bbm=2.0, kcm=1.5):
    basis = sma(c, n)
    dev = bbm * stdev(c, n)
    ub, lb = basis + dev, basis - dev
    rng = sma(tr_(h, l, c), n)
    uk, lk = basis + kcm * rng, basis - kcm * rng
    sqz = (lb > lk) & (ub < uk)
    mid = ((hh(h, n) + ll(l, n)) / 2 + basis) / 2
    mom = linreg_end(c - mid, n)
    pm = shift(mom, 1)
    ok = ~np.isnan(mom) & ~np.isnan(pm)
    le = ok & ~sqz & (mom > 0) & (mom > pm)
    se = ok & ~sqz & (mom < 0) & (mom < pm)
    lx = ok & (mom < 0)
    sx = ok & (mom > 0)
    return hold(le, lx, se, sx)


def wavetrend(o, h, l, c, v, n1=10, n2=21):
    ap = (h + l + c) / 3
    esa = ema(ap, n1)
    d = ema(np.abs(ap - esa), n1)
    ci = (ap - esa) / (0.015 * d)
    wt1 = ema(ci, n2)
    wt2 = sma(wt1, 4)
    le = cross_up(wt1, wt2)
    se = cross_dn(wt1, wt2)
    return hold(le, _blank(c), se, _blank(c))


@njit(cache=True)
def _qqe(c, rn, sf, qq):
    N = len(c)
    r = rsi(c, rn)
    rm = ema(r, sf)
    w = rn * 2 - 1
    a = np.full(N, NAN)
    for i in range(1, N):
        if rm[i] == rm[i] and rm[i - 1] == rm[i - 1]:
            a[i] = abs(rm[i - 1] - rm[i])
    ma = ema(a, w)
    dar = ema(ma, w) * qq
    lb = np.full(N, NAN)
    sb = np.full(N, NAN)
    st = np.zeros(N)
    tr = 1.0
    for i in range(N):
        if dar[i] != dar[i]:
            continue
        nl = rm[i] - dar[i]
        ns = rm[i] + dar[i]
        if i > 0 and lb[i - 1] == lb[i - 1]:
            if rm[i - 1] > lb[i - 1] and rm[i] > lb[i - 1]:
                lb[i] = max(lb[i - 1], nl)
            else:
                lb[i] = nl
            if rm[i - 1] < sb[i - 1] and rm[i] < sb[i - 1]:
                sb[i] = min(sb[i - 1], ns)
            else:
                sb[i] = ns
            if rm[i] > sb[i - 1] and rm[i - 1] <= sb[i - 1]:
                tr = 1.0
            elif rm[i] < lb[i - 1] and rm[i - 1] >= lb[i - 1]:
                tr = -1.0
        else:
            lb[i] = nl
            sb[i] = ns
        st[i] = tr
    return st


def qqe(o, h, l, c, v, rn=14, sf=5, qq=4.236):
    return _qqe(c, int(rn), int(sf), float(qq))


def hma(o, h, l, c, v, n=21):
    n = int(n)
    x = wma(2 * wma(c, max(n // 2, 1)) - wma(c, n), max(int(np.sqrt(n)), 1))
    p = shift(x, 2)
    ok = ~np.isnan(x) & ~np.isnan(p)
    le = ok & (x > p)
    se = ok & (x < p)
    return hold(le, _blank(c), se, _blank(c))


@njit(cache=True)
def _kama(c, n, fast, slow):
    N = len(c)
    k = np.full(N, NAN)
    fs = 2.0 / (fast + 1)
    ss = 2.0 / (slow + 1)
    if N <= n:
        return k
    k[n] = c[n]
    for i in range(n + 1, N):
        ch = abs(c[i] - c[i - n])
        vol = 0.0
        for j in range(n):
            vol += abs(c[i - j] - c[i - j - 1])
        er = ch / vol if vol > 0 else 0.0
        sc = (er * (fs - ss) + ss) ** 2
        k[i] = k[i - 1] + sc * (c[i] - k[i - 1])
    return k


def kama(o, h, l, c, v, n=10, fast=2, slow=30):
    k = _kama(c, int(n), int(fast), int(slow))
    le = gt(c, k) & gt(k, shift(k, 1))
    se = lt(c, k) & lt(k, shift(k, 1))
    lx = lt(c, k)
    sx = gt(c, k)
    return hold(le, lx, se, sx)


@njit(cache=True)
def _chandelier(h, l, c, n, m):
    a = atr(h, l, c, n)
    hi = hh(h, n)
    lo = ll(l, n)
    N = len(c)
    st = np.zeros(N)
    d = 1.0
    ls = np.full(N, NAN)
    ss = np.full(N, NAN)
    for i in range(N):
        if a[i] != a[i] or hi[i] != hi[i]:
            continue
        lsi = hi[i] - m * a[i]
        ssi = lo[i] + m * a[i]
        if i > 0 and ls[i - 1] == ls[i - 1]:
            if c[i - 1] > ls[i - 1]:
                lsi = max(lsi, ls[i - 1])
            if c[i - 1] < ss[i - 1]:
                ssi = min(ssi, ss[i - 1])
            if c[i] > ss[i - 1]:
                d = 1.0
            elif c[i] < ls[i - 1]:
                d = -1.0
        ls[i] = lsi
        ss[i] = ssi
        st[i] = d
    return st


def chandelier(o, h, l, c, v, n=22, m=3.0):
    return _chandelier(h, l, c, int(n), float(m))


@njit(cache=True)
def _psar(h, l, af0, afs, afm):
    N = len(h)
    st = np.zeros(N)
    if N < 3:
        return st
    bull = True
    sar = l[0]
    ep = h[0]
    af = af0
    st[0] = 0.0
    for i in range(1, N):
        sar = sar + af * (ep - sar)
        if bull:
            sar = min(sar, l[i - 1], l[i - 2] if i >= 2 else l[i - 1])
            if l[i] < sar:
                bull = False
                sar = ep
                ep = l[i]
                af = af0
            else:
                if h[i] > ep:
                    ep = h[i]
                    af = min(af + afs, afm)
        else:
            sar = max(sar, h[i - 1], h[i - 2] if i >= 2 else h[i - 1])
            if h[i] > sar:
                bull = True
                sar = ep
                ep = h[i]
                af = af0
            else:
                if l[i] < ep:
                    ep = l[i]
                    af = min(af + afs, afm)
        st[i] = 1.0 if bull else -1.0
    return st


def psar(o, h, l, c, v, af0=0.02, afs=0.02, afm=0.2):
    st = _psar(h, l, float(af0), float(afs), float(afm))
    st[:30] = 0.0
    return st


def vortex(o, h, l, c, v, n=14):
    n = int(n)
    N = len(c)
    vmp = np.full(N, NAN)
    vmm = np.full(N, NAN)
    vmp[1:] = np.abs(h[1:] - l[:-1])
    vmm[1:] = np.abs(l[1:] - h[:-1])
    t = tr_(h, l, c)
    t[0] = NAN
    s = sma(t, n) * n
    vip = sma(vmp, n) * n / s
    vim = sma(vmm, n) * n / s
    le = gt(vip, vim)
    se = lt(vip, vim)
    return hold(le, _blank(c), se, _blank(c))


@njit(cache=True)
def _aroon(h, l, n):
    N = len(h)
    up = np.full(N, NAN)
    dn = np.full(N, NAN)
    for i in range(n, N):
        bi = 0
        bj = 0
        mx = h[i - n]
        mn = l[i - n]
        for j in range(n + 1):
            if h[i - n + j] >= mx:
                mx = h[i - n + j]
                bi = j
            if l[i - n + j] <= mn:
                mn = l[i - n + j]
                bj = j
        up[i] = 100.0 * bi / n
        dn[i] = 100.0 * bj / n
    return up, dn


def aroon(o, h, l, c, v, n=25, thr=50):
    up, dn = _aroon(h, l, int(n))
    osc = up - dn
    le = gt(osc, np.full(len(c), float(thr)))
    se = lt(osc, np.full(len(c), -float(thr)))
    return hold(le, lt(osc, np.zeros(len(c))), se, gt(osc, np.zeros(len(c))))


@njit(cache=True)
def _dmi(h, l, c, n):
    N = len(c)
    pdm = np.zeros(N)
    mdm = np.zeros(N)
    for i in range(1, N):
        u = h[i] - h[i - 1]
        d = l[i - 1] - l[i]
        if u > d and u > 0:
            pdm[i] = u
        if d > u and d > 0:
            mdm[i] = d
    pdm[0] = NAN
    mdm[0] = NAN
    t = tr_(h, l, c)
    t[0] = NAN
    a = rma(t, n)
    pdi = 100 * rma(pdm, n) / a
    mdi = 100 * rma(mdm, n) / a
    dx = np.full(N, NAN)
    for i in range(N):
        if pdi[i] == pdi[i] and (pdi[i] + mdi[i]) > 0:
            dx[i] = 100 * abs(pdi[i] - mdi[i]) / (pdi[i] + mdi[i])
    adx = rma(dx, n)
    return pdi, mdi, adx


def adx_dmi(o, h, l, c, v, n=14, thr=20):
    pdi, mdi, adx = _dmi(h, l, c, int(n))
    le = gt(pdi, mdi) & gt(adx, np.full(len(c), float(thr)))
    se = lt(pdi, mdi) & gt(adx, np.full(len(c), float(thr)))
    return hold(le, lt(pdi, mdi), se, gt(pdi, mdi))


def trix(o, h, l, c, v, n=15, sig=9):
    t = ema(ema(ema(np.log(c), int(n)), int(n)), int(n))
    r = t - shift(t, 1)
    s = sma(r, int(sig))
    le = gt(r, s)
    se = lt(r, s)
    return hold(le, _blank(c), se, _blank(c))


@njit(cache=True)
def _fisher(h, l, n):
    N = len(h)
    hl2 = (h + l) / 2
    hi = hh(hl2, n)
    lo = ll(hl2, n)
    x = 0.0
    f = 0.0
    out = np.full(N, NAN)
    for i in range(N):
        if hi[i] != hi[i]:
            continue
        rg = hi[i] - lo[i]
        r = 0.0 if rg == 0 else (hl2[i] - lo[i]) / rg - 0.5
        x = 0.33 * 2 * r + 0.67 * x
        x = min(max(x, -0.999), 0.999)
        f = 0.5 * np.log((1 + x) / (1 - x)) + 0.5 * f
        out[i] = f
    return out


def fisher(o, h, l, c, v, n=9):
    f = _fisher(h, l, int(n))
    p = shift(f, 1)
    le = gt(f, p)
    se = lt(f, p)
    return hold(le, _blank(c), se, _blank(c))


@njit(cache=True)
def _streak(c):
    N = len(c)
    s = np.zeros(N)
    for i in range(1, N):
        if c[i] > c[i - 1]:
            s[i] = s[i - 1] + 1 if s[i - 1] > 0 else 1
        elif c[i] < c[i - 1]:
            s[i] = s[i - 1] - 1 if s[i - 1] < 0 else -1
    return s


@njit(cache=True)
def _prank(x, n):
    N = len(x)
    out = np.full(N, NAN)
    for i in range(n, N):
        k = 0
        for j in range(1, n + 1):
            if x[i - j] < x[i]:
                k += 1
        out[i] = 100.0 * k / n
    return out


def connors(o, h, l, c, v, rn=3, sn=2, pn=100, ma=200, lo=10, hi=70):
    N = len(c)
    roc = np.zeros(N)
    roc[1:] = c[1:] / c[:-1] - 1
    crsi = (rsi(c, int(rn)) + rsi(_streak(c), int(sn)) + _prank(roc, int(pn))) / 3
    m = sma(c, int(ma))
    ok = ~np.isnan(crsi) & ~np.isnan(m)
    le = ok & (crsi < lo) & (c > m)
    se = ok & (crsi > 100 - lo) & (c < m)
    lx = ok & (crsi > hi)
    sx = ok & (crsi < 100 - hi)
    return hold(le, lx, se, sx)


@njit(cache=True)
def _stc(c, fast, slow, cyc):
    N = len(c)
    macd = ema(c, fast) - ema(c, slow)
    lo1 = ll(macd, cyc)
    hi1 = hh(macd, cyc)
    pf = np.full(N, NAN)
    pff = np.full(N, NAN)
    f1p = 0.0
    f2p = 0.0
    pfp = NAN
    pffp = NAN
    f1 = np.full(N, NAN)
    for i in range(N):
        if lo1[i] != lo1[i]:
            continue
        rg = hi1[i] - lo1[i]
        f1[i] = (macd[i] - lo1[i]) / rg * 100 if rg > 0 else (f1[i - 1] if i > 0 and f1[i - 1] == f1[i - 1] else 50.0)
        if pfp != pfp:
            pf[i] = f1[i]
        else:
            pf[i] = pfp + 0.5 * (f1[i] - pfp)
        pfp = pf[i]
    lo2 = ll(pf, cyc)
    hi2 = hh(pf, cyc)
    f2 = np.full(N, NAN)
    for i in range(N):
        if lo2[i] != lo2[i]:
            continue
        rg = hi2[i] - lo2[i]
        f2[i] = (pf[i] - lo2[i]) / rg * 100 if rg > 0 else (f2[i - 1] if i > 0 and f2[i - 1] == f2[i - 1] else 50.0)
        if pffp != pffp:
            pff[i] = f2[i]
        else:
            pff[i] = pffp + 0.5 * (f2[i] - pffp)
        pffp = pff[i]
    return pff


def stc(o, h, l, c, v, fast=23, slow=50, cyc=10, lo=25, hi=75):
    s = _stc(c, int(fast), int(slow), int(cyc))
    le = cross_up(s, float(lo))
    se = cross_dn(s, float(hi))
    return hold(le, _blank(c), se, _blank(c))


def elder(o, h, l, c, v, n=13):
    e = ema(c, int(n))
    bull = h - e
    bear = l - e
    pe = shift(e, 1)
    le = gt(e, pe) & lt(bear, np.zeros(len(c))) & gt(bear, shift(bear, 1))
    se = lt(e, pe) & gt(bull, np.zeros(len(c))) & lt(bull, shift(bull, 1))
    return hold(le, lt(e, pe), se, gt(e, pe))


def heikin(o, h, l, c, v, k=2):
    N = len(c)
    hc = (o + h + l + c) / 4
    ho = np.empty(N)
    ho[0] = (o[0] + c[0]) / 2
    for i in range(1, N):
        ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    g = (hc > ho).astype(float)
    r = (hc < ho).astype(float)
    k = int(k)
    gs = np.convolve(g, np.ones(k))[:N]
    rs = np.convolve(r, np.ones(k))[:N]
    gs[:k + 5] = 0
    rs[:k + 5] = 0
    le = gs >= k
    se = rs >= k
    return hold(le, _blank(c), se, _blank(c))


def donchian(o, h, l, c, v, n=20, nx=10):
    hi = shift(hh(h, int(n)), 1)
    lo = shift(ll(l, int(n)), 1)
    hx = shift(hh(h, int(nx)), 1)
    lx_ = shift(ll(l, int(nx)), 1)
    return hold(gt(c, hi), lt(c, lx_), lt(c, lo), gt(c, hx))


def keltner(o, h, l, c, v, n=20, m=2.0):
    e = ema(c, int(n))
    a = atr(h, l, c, int(n))
    up = e + m * a
    dn = e - m * a
    return hold(gt(c, up), lt(c, e), lt(c, dn), gt(c, e))


def macd(o, h, l, c, v, f=12, s=26, sg=9):
    m = ema(c, int(f)) - ema(c, int(s))
    sig = ema(m, int(sg))
    return hold(gt(m, sig), _blank(c), lt(m, sig), _blank(c))


def stochrsi(o, h, l, c, v, rn=14, sn=14, k=3, d=3, os_=20, ob=80):
    r = rsi(c, int(rn))
    lo = ll(r, int(sn))
    hi = hh(r, int(sn))
    raw = 100 * (r - lo) / np.where(hi - lo == 0, NAN, hi - lo)
    kk = sma(raw, int(k))
    dd = sma(kk, int(d))
    le = cross_up(kk, dd) & lt(kk, np.full(len(c), float(os_)))
    se = cross_dn(kk, dd) & gt(kk, np.full(len(c), float(ob)))
    lx = gt(kk, np.full(len(c), float(ob)))
    sx = lt(kk, np.full(len(c), float(os_)))
    return hold(le, lx, se, sx)


def willr(o, h, l, c, v, n=14):
    hi = hh(h, int(n))
    lo = ll(l, int(n))
    w = -100 * (hi - c) / np.where(hi - lo == 0, NAN, hi - lo)
    le = cross_up(w, -80.0)
    se = cross_dn(w, -20.0)
    return hold(le, gt(w, np.full(len(c), -20.0)), se, lt(w, np.full(len(c), -80.0)))


def cci(o, h, l, c, v, n=20, lvl=100):
    tp = (h + l + c) / 3
    m = sma(tp, int(n))
    md = np.full(len(c), NAN)
    n = int(n)
    for i in range(n - 1, len(c)):
        if m[i] == m[i]:
            md[i] = np.mean(np.abs(tp[i - n + 1:i + 1] - m[i]))
    x = (tp - m) / (0.015 * md)
    z = np.zeros(len(c))
    return hold(gt(x, np.full(len(c), float(lvl))), lt(x, z), lt(x, np.full(len(c), -float(lvl))), gt(x, z))


def coppock(o, h, l, c, v, w=10, r1=14, r2=11):
    roc = lambda k: 100 * (c / shift(c, int(k)) - 1)
    cp = wma(roc(r1) + roc(r2), int(w))
    p = shift(cp, 1)
    pp = shift(cp, 2)
    up = gt(cp, p) & ~lt(p, pp)  # rising now
    turn_up = gt(cp, p) & ~gt(p, pp)
    turn_dn = lt(cp, p) & ~lt(p, pp)
    z = np.zeros(len(c))
    le = turn_up & lt(cp, z)
    se = turn_dn & gt(cp, z)
    return hold(le, turn_dn, se, turn_up)


def kst(o, h, l, c, v, a=10, sg=9):
    a = int(a)
    rocs = [100 * (c / shift(c, int(k)) - 1) for k in (a, a * 3 // 2, 2 * a, 3 * a)]
    sm = [sma(r, int(s)) for r, s in zip(rocs, (a, a, a, a * 3 // 2))]
    k = sm[0] + 2 * sm[1] + 3 * sm[2] + 4 * sm[3]
    s = sma(k, int(sg))
    return hold(gt(k, s), _blank(c), lt(k, s), _blank(c))


def bb_rev(o, h, l, c, v, n=20, m=2.0):
    b = sma(c, int(n))
    d = m * stdev(c, int(n))
    return hold(lt(c, b - d), gt(c, b), gt(c, b + d), lt(c, b))


def bb_brk(o, h, l, c, v, n=20, m=2.0):
    b = sma(c, int(n))
    d = m * stdev(c, int(n))
    return hold(gt(c, b + d), lt(c, b), lt(c, b - d), gt(c, b))


def rsi_rev(o, h, l, c, v, n=14, lo=30, hi=70):
    r = rsi(c, int(n))
    f = lambda x: np.full(len(c), float(x))
    return hold(lt(r, f(lo)), gt(r, f(50)), gt(r, f(hi)), lt(r, f(50)))


def rsi_trend(o, h, l, c, v, n=14, band=5):
    r = rsi(c, int(n))
    f = lambda x: np.full(len(c), float(x))
    return hold(gt(r, f(50 + band)), lt(r, f(50)), lt(r, f(50 - band)), gt(r, f(50)))


def ao(o, h, l, c, v, f=5, s=34):
    hl2 = (h + l) / 2
    a = sma(hl2, int(f)) - sma(hl2, int(s))
    z = np.zeros(len(c))
    return hold(gt(a, z), _blank(c), lt(a, z), _blank(c))


def ema_cross(o, h, l, c, v, f=9, s=21):
    a, b = ema(c, int(f)), ema(c, int(s))
    return hold(gt(a, b), _blank(c), lt(a, b), _blank(c))


def tema_cross(o, h, l, c, v, f=9, s=21):
    def tema(x, n):
        e1 = ema(x, n)
        e2 = ema(e1, n)
        e3 = ema(e2, n)
        return 3 * e1 - 3 * e2 + e3
    a, b = tema(c, int(f)), tema(c, int(s))
    return hold(gt(a, b), _blank(c), lt(a, b), _blank(c))


def sma_filter(o, h, l, c, v, n=100):
    m = sma(c, int(n))
    return hold(gt(c, m), _blank(c), lt(c, m), _blank(c))


def roc_mom(o, h, l, c, v, n=30):
    r = c / shift(c, int(n)) - 1
    z = np.zeros(len(c))
    return hold(gt(r, z), _blank(c), lt(r, z), _blank(c))


def obv(o, h, l, c, v, n=30):
    d = np.zeros(len(c))
    d[1:] = np.sign(c[1:] - c[:-1])
    ob = np.cumsum(d * v)
    m = sma(ob, int(n))
    return hold(gt(ob, m), _blank(c), lt(ob, m), _blank(c))


def mfi(o, h, l, c, v, n=14, lo=20, hi=80):
    tp = (h + l + c) / 3
    mf = tp * v
    N = len(c)
    pos = np.zeros(N)
    neg = np.zeros(N)
    pos[1:] = np.where(tp[1:] > tp[:-1], mf[1:], 0)
    neg[1:] = np.where(tp[1:] < tp[:-1], mf[1:], 0)
    ps = sma(pos, int(n)) * n
    ns = sma(neg, int(n)) * n
    m = 100 - 100 / (1 + ps / np.where(ns == 0, NAN, ns))
    f = lambda x: np.full(N, float(x))
    return hold(lt(m, f(lo)), gt(m, f(50)), gt(m, f(hi)), lt(m, f(50)))


def cmf(o, h, l, c, v, n=20, band=0.05):
    rg = np.where(h - l == 0, NAN, h - l)
    mfv = ((c - l) - (h - c)) / rg * v
    x = sma(np.nan_to_num(mfv), int(n)) / np.where(sma(v, int(n)) == 0, NAN, sma(v, int(n)))
    x[:int(n)] = NAN
    return hold(gt(x, np.full(len(c), band)), lt(x, np.zeros(len(c))), lt(x, np.full(len(c), -band)), gt(x, np.zeros(len(c))))


# name -> (func, base params, scalable groups, kind)
REG = {
    "supertrend": (supertrend, dict(n=10, m=3.0), [("n",), ("m",)], "trend"),
    "ichimoku": (ichimoku, dict(t=9, k=26, sb=52), [("t", "k", "sb")], "trend"),
    "squeeze": (squeeze, dict(n=20, bbm=2.0, kcm=1.5), [("n",), ("kcm",)], "trend"),
    "wavetrend": (wavetrend, dict(n1=10, n2=21), [("n1",), ("n2",)], "osc"),
    "qqe": (qqe, dict(rn=14, sf=5, qq=4.236), [("rn",), ("sf",), ("qq",)], "trend"),
    "hma": (hma, dict(n=21), [("n",)], "trend"),
    "kama": (kama, dict(n=10, fast=2, slow=30), [("n",), ("slow",)], "trend"),
    "chandelier": (chandelier, dict(n=22, m=3.0), [("n",), ("m",)], "trend"),
    "psar": (psar, dict(af0=0.02, afs=0.02, afm=0.2), [("af0", "afs"), ("afm",)], "trend"),
    "vortex": (vortex, dict(n=14), [("n",)], "trend"),
    "aroon": (aroon, dict(n=25, thr=50), [("n",), ("thr",)], "trend"),
    "adx_dmi": (adx_dmi, dict(n=14, thr=20), [("n",), ("thr",)], "trend"),
    "trix": (trix, dict(n=15, sig=9), [("n",), ("sig",)], "trend"),
    "fisher": (fisher, dict(n=9), [("n",)], "osc"),
    "connors": (connors, dict(rn=3, sn=2, pn=100, ma=200, lo=10, hi=70), [("ma",), ("lo",), ("hi",)], "meanrev"),
    "stc": (stc, dict(fast=23, slow=50, cyc=10), [("fast", "slow"), ("cyc",)], "trend"),
    "elder": (elder, dict(n=13), [("n",)], "trend"),
    "heikin": (heikin, dict(k=2), [("k",)], "trend"),
    "donchian": (donchian, dict(n=20, nx=10), [("n", "nx"), ("nx",)], "trend"),
    "keltner": (keltner, dict(n=20, m=2.0), [("n",), ("m",)], "trend"),
    "macd": (macd, dict(f=12, s=26, sg=9), [("f", "s", "sg"), ("sg",)], "trend"),
    "stochrsi": (stochrsi, dict(rn=14, sn=14, k=3, d=3), [("rn", "sn"), ("k", "d")], "meanrev"),
    "willr": (willr, dict(n=14), [("n",)], "meanrev"),
    "cci": (cci, dict(n=20, lvl=100), [("n",), ("lvl",)], "trend"),
    "coppock": (coppock, dict(w=10, r1=14, r2=11), [("w", "r1", "r2")], "trend"),
    "kst": (kst, dict(a=10, sg=9), [("a",), ("sg",)], "trend"),
    "bb_rev": (bb_rev, dict(n=20, m=2.0), [("n",), ("m",)], "meanrev"),
    "bb_brk": (bb_brk, dict(n=20, m=2.0), [("n",), ("m",)], "trend"),
    "rsi_rev": (rsi_rev, dict(n=14, lo=30, hi=70), [("n",), ("lo",)], "meanrev"),
    "rsi_trend": (rsi_trend, dict(n=14, band=5), [("n",), ("band",)], "trend"),
    "ao": (ao, dict(f=5, s=34), [("f", "s")], "trend"),
    "ema_cross": (ema_cross, dict(f=9, s=21), [("f", "s")], "trend"),
    "tema_cross": (tema_cross, dict(f=9, s=21), [("f", "s")], "trend"),
    "sma_filter": (sma_filter, dict(n=100), [("n",)], "trend"),
    "roc_mom": (roc_mom, dict(n=30), [("n",)], "trend"),
    "obv": (obv, dict(n=30), [("n",)], "flow"),
    "mfi": (mfi, dict(n=14, lo=20, hi=80), [("n",), ("lo",)], "meanrev"),
    "cmf": (cmf, dict(n=20, band=0.05), [("n",), ("band",)], "flow"),
}


def cells(name, scales=(0.67, 1.5)):
    """classic cell + each scalable group scaled down / up (neighbourhood)."""
    fn, base, groups, kind = REG[name]
    out = [dict(base)]
    for g in groups:
        for s in scales:
            p = dict(base)
            for k in g:
                v = base[k]
                if isinstance(v, int):
                    p[k] = max(2, int(round(v * s)))
                else:
                    p[k] = round(v * s, 3)
            if g == ("thr",) or g == ("lo",) or g == ("band",) or g == ("lvl",):
                pass
            if p not in out:
                out.append(p)
    return out


# ------------------------------------------------------------------ quick simulator (HTF, per coin)
@njit(cache=True)
def sim_coin(state, close, fee):
    N = len(close)
    r = np.zeros(N)
    for i in range(1, N):
        s = state[i - 1]
        sp = state[i - 2] if i >= 2 else 0.0
        r[i] = s * (close[i] / close[i - 1] - 1.0) - fee * abs(s - sp)
    return r
