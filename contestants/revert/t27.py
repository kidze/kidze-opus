from lib import *
import strategy_primary as sp
exec(open("t26.py").read().split("lc=np.log")[0].split("bars=load_dev()")[1])
bars=load_dev()
lc=np.log(bars.close)
def build(sig_win, pw, lo, hi, thr=4.0, sl=sp.SLEEVES, wsig_win=None):
    sig=lc.diff().rolling(sig_win,min_periods=sig_win//2).std()
    wsig = sig if wsig_win is None else lc.diff().rolling(wsig_win,min_periods=wsig_win//2).std()
    ref = wsig[list(sp.COINS)].median().median()
    W=np.zeros(bars.close.shape)
    for L,drop,hold in sl:
        r=lc.diff(L); z=(r/(sig*np.sqrt(L))).to_numpy(float); rr=r.to_numpy(float)
        for j,c in enumerate(bars.coins):
            if c in sp.COINS:
                wv=(0.3*np.clip((ref/wsig[c])**pw,lo,hi)).to_numpy(float)
                W[:,j]+=_sl(z[:,j],rr[:,j],bars.valid[c].to_numpy(bool),thr,drop,hold,wv)
    return pd.DataFrame(W,index=bars.index,columns=bars.coins)
S=dict(start="2020-01-01",end="2024-01-01")
for sw in [864,2016,4032]:
    scored(build(sw,1.0,0.4,2.5),bars,tag=f"sig_win {sw}",**S)
for lo,hi in [(0.25,4),(0.4,2.5),(0.5,2.0),(0.7,1.5)]:
    scored(build(2016,1.0,lo,hi),bars,tag=f"clip {lo}-{hi}",**S)
for thr in [3.5,4,4.5]:
    scored(build(2016,1.0,0.4,2.5,thr=thr),bars,tag=f"thr {thr}",**S)
for wsw in [288,864,8064]:
    scored(build(2016,1.0,0.4,2.5,wsig_win=wsw),bars,tag=f"weight-vol win {wsw}",**S)
