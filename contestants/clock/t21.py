from h import *
import warnings; warnings.filterwarnings("ignore")
from night import *
W,d,lr = night_weights_hourly(bars)
dow = pd.Series(W.index.dayofweek,index=W.index)
def mask_days(W, days_ok, Es=(17,18,19,20,21,22), Ln=10):
    # entries on disallowed weekdays are removed: rebuild per tranche
    pass
# rebuild with day mask on the signal
import night
def build(days_ok, **kw):
    import types
    Wd,dd,lrr = None,None,None
    orig = night.hold_from_entries
    def masked(sig, entry_hours, Ln):
        ok = np.asarray(sig.index.dayofweek.isin(days_ok))
        sig2 = sig.mul(ok[:,None],axis=0)
        return orig(sig2, entry_hours, Ln)
    night.hold_from_entries = masked
    try: out = night.night_weights_hourly(bars, **kw)
    finally: night.hold_from_entries = orig
    return out
for name,days in (("all",[0,1,2,3,4,5,6]),("Mon-Fri",[0,1,2,3,4]),("Mon-Thu+Sat?",[0,1,2,3,4,5]),("Tue-Fri",[1,2,3,4])):
    Wd,dd,lrr = build(days)
    ev(Wd,label=name)
Wd,dd,lrr = build([0,1,2,3,4])
ev(Wd,start="2023-01-01",end="2024-01-01",label="MonFri 2023")
ev(Wd,start="2020-01-01",end="2024-01-01",label="MonFri 2020-23")
ev(Wd,start="2020-01-01",end="2024-01-01",fee=0.002,label="MonFri 2020-23 2xfee")
