from lib import *
from zoneinfo import ZoneInfo

@njit(cache=True)
def orb_dir(close, high, low, starts, R, H, stopmode, maxtr, minw, maxw, rngfilter, atrd):
    """starts: array of 5m indices where a session begins (bar index whose open == session start).
    range = bars [s, s+R); trade bars s+R .. s+H-1 (decision at close of bar); flat at close of bar s+H-1."""
    n = len(close)
    d = np.zeros(n); sz = np.zeros(n)
    for si in range(len(starts)):
        s = starts[si]
        if s + H > n or s < 1: continue
        hi = -1e300; lo = 1e300
        bad = False
        for j in range(s, s+R):
            if np.isnan(close[j]): bad = True; break
            if high[j] > hi: hi = high[j]
            if low[j] < lo: lo = low[j]
        if bad: continue
        mid = 0.5*(hi+lo)
        w = (hi-lo)/mid
        if w < minw or w > maxw: continue
        if rngfilter > 0 and not (w < rngfilter*atrd[s]): continue
        pos = 0; ntr = 0
        for j in range(s+R, s+H):
            if pos == 0 and ntr < maxtr:
                if close[j] > hi: pos = 1; ntr += 1
                elif close[j] < lo: pos = -1; ntr += 1
            elif pos == 1:
                if (stopmode == 0 and close[j] < lo) or (stopmode == 1 and close[j] < mid): pos = 0
            elif pos == -1:
                if (stopmode == 0 and close[j] > hi) or (stopmode == 1 and close[j] > mid): pos = 0
            if j == s + H - 1: pos = 0
            d[j] = pos
            sz[j] = w
    return d, sz

def session_starts(index, kind, off_min=0):
    """5m index positions of session starts. kind 'utc' = 00:00 UTC + off_min; 'us' = 09:30 New York (DST aware)"""
    days = pd.date_range(index[0].normalize(), index[-1].normalize(), freq="D", tz="UTC")
    if kind == "utc":
        st = days + pd.Timedelta(minutes=off_min)
    else:
        ny = ZoneInfo("America/New_York")
        st = []
        for dd in days:
            t = pd.Timestamp(dd.year, dd.month, dd.day, 9, 30, tz=ny).tz_convert("UTC")
            st.append(t)
        st = pd.DatetimeIndex(st)
        # weekdays only
        st = st[st.tz_convert(ny).dayofweek < 5]
    pos = index.searchsorted(st)
    ok = (pos < len(index)) & (index[np.minimum(pos, len(index)-1)] == st)
    return pos[ok].astype(np.int64)

def build_orb(kind, Rm, Hh, stopmode=0, maxtr=1, off_min=0, risk=0.005, wcap=3.0, minw=0.0, maxw=1.0, rngfilter=0.0):
    b = bars(); idx = b.index
    starts = session_starts(idx, kind, off_min)
    # daily ATR proxy (range pct of previous days), on 5m grid
    d1 = b.resample("1D")
    atrd = ((d1.high-d1.low)/d1.close).rolling(14).mean()
    atr5 = d1.to_5m(atrd)
    W = pd.DataFrame(0.0, index=idx, columns=b.coins)
    for c in b.coins:
        dr, sz = orb_dir(b.close[c].to_numpy(), b.high[c].to_numpy(), b.low[c].to_numpy(), starts, Rm//5, Hh*12, stopmode, maxtr, minw, maxw, rngfilter, atr5[c].fillna(1e9).to_numpy())
        # weight decided at close of bar j; frozen sizing risk/width
        wv = np.where(sz>0, np.minimum(wcap, risk/np.maximum(sz,1e-6)), 0.0)
        W[c] = dr*wv
    return W

if __name__=="__main__":
    for kind,off in [("utc",0),("us",0)]:
        for Rm in [30,60,120,240]:
            for Hh in [8,16,24] if kind=="utc" else [4,6.5]:
                for sm in [0,1]:
                    W = build_orb(kind, Rm, int(Hh), sm, off_min=off) if kind=="utc" else build_orb(kind, Rm, int(Hh), sm)
                    o,_ = ev(W); show(f"{kind} R{Rm} H{Hh} stop{sm}", o)
