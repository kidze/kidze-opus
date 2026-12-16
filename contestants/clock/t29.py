from h import *
import warnings; warnings.filterwarnings("ignore")
import night
src=open('t21.py').read()
exec(src[src.index("def build"):src.index("for name,days")])
# vol-scaled variant: monkeypatch hold_from_entries to scale signal by target/vol at entry
d1=bars.resample("1h")
lr=np.log(d1.close/d1.close.shift(1))
vol=lr.rolling(720,min_periods=360).std()
def run(power,tgt):
    orig=night.hold_from_entries
    scale=(tgt/(vol*np.sqrt(24)))**power
    scale=scale.clip(0.25,4.0).fillna(1.0)
    def masked(sig,entry_hours,Ln):
        ok=np.asarray(sig.index.dayofweek.isin([0,1,2,3,4]))
        sig2=sig.mul(ok[:,None],axis=0)*scale.reindex(sig.index)
        return orig(sig2,entry_hours,Ln)
    night.hold_from_entries=masked
    try: out=night.night_weights_hourly(bars,thr=1.25,Lps=(8,10,12,14))
    finally: night.hold_from_entries=orig
    return out[0]
for power in (0,0.5,1.0):
    W=run(power,0.05)
    ev(W,label=f"volscale p{power}")
