s = open("core.py").read()
s = s.replace('def directions(bars, tf="4h", Ns=(40, 80, 160), mratio=0.5, filters=((10, 60, 1.0),), shorts=True):\n    d = bars.resample(tf)',
 'def directions(bars, tf="4h", Ns=(40, 80, 160), mratio=0.5, filters=((10, 60, 1.0),), shorts=True, offset_h=0):\n    d = bars.resample(tf, origin=pd.Timestamp("1970-01-01", tz="UTC") + pd.Timedelta(hours=offset_h)) if offset_h else bars.resample(tf)')
s = s.replace('''            k = widx.get(t_close - pd.Timedelta("4h"))       # last 4h bar before that close
            if k is None: continue''','''            k = int(d.index.searchsorted(t_close - barlen, side="right")) - 1   # last HTF bar closed by t_close
            if k < 0: continue''')
s = s.replace("        Wn = W.to_numpy(); widx = {t: k for k, t in enumerate(d.index)}","        Wn = W.to_numpy(); barlen = d.bar_len")
s = s.replace('def make(bars, tf="4h", **kw):\n    dk = {k: kw.pop(k) for k in list(kw) if k in ("Ns","mratio","filters","shorts")}',
 'def make(bars, tf="4h", **kw):\n    dk = {k: kw.pop(k) for k in list(kw) if k in ("Ns","mratio","filters","shorts","offset_h")}')
open("core.py","w").write(s)
