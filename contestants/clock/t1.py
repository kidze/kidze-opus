from h import *
import time
t=time.time()
Lp,Ln,E=12,8,22
prev = LR.rolling(Lp).sum()
vol = LR.rolling(24*30).std()
z = prev/(vol*np.sqrt(Lp))
for thr in (0,0.5,1.0):
    sig = np.sign(prev)*(z.abs()>thr)/6
    W = hold_from_entries(sig,[E],Ln)
    ev(W,label=f"E{E} Lp{Lp} Ln{Ln} thr{thr}")
print(time.time()-t)
