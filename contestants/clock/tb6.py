from tb3 import *
zc=lambda m,z:np.minimum(z,2.0)
Wn=manage(signals2(zc))
rep("night",Wn)
for Es,Lps,Ln in (((9,10,11),(8,12),10),((11,12,13),(8,12),10),((12,13,14),(8,12),12),((1,2,3),(8,12),10),((3,4,5,6),(8,12),10),((6,7,8),(8,12),10)):
    Wa=manage(signals2(zc,Es=Es,Lps=Lps),Ln=Ln)
    rep(f"alone {Es}",Wa); rep("  night+0.5x",Wn+0.5*Wa)
