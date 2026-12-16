from lab import *
for lb in [48,96,168,240,336,480,720,1080,1440,2160]:
    rep(ts_ratio([lb]), f'lb{lb}')
for reb in [4,8,12,24,48,72]:
    rep(ts_ratio([168,336,720],reb=reb), f'ens reb{reb}')
for thr in [0.1,0.2,0.4]:
    rep(ts_ratio([168,336,720],thr=thr), f'ens thr{thr}')
rep(ts_ratio([168,336,720],invvol=True), 'ens invvol')
rep(ts_ratio([168,336,720],soft=1.0), 'ens soft1')
rep(ts_ratio([168,336,720],soft=0.5), 'ens soft.5')
rep(ts_ratio([168,336,720],hedge=False), 'ens nohedge')
