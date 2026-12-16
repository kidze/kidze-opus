from lib import *
import itertools
bars=load_dev()
Ls=(6,12,24,48,72)
Zc = zscores2(bars,Ls)
base=[(12,4,.06,24),(24,4,.08,36),(48,4,.09,36)]
w=sleeves3(bars,Zc,Ls,base); scored(w,bars,tag="BASE")
res=[]
for dthr,dD,fT in itertools.product([-0.5,0,0.5],[-0.015,0,0.015],[0.67,1,1.5]):
    specs=[(L,thr+dthr,D+dD,int(T*fT)) for (L,thr,D,T) in base]
    w=sleeves3(bars,Zc,Ls,specs)
    s,r,m=scored(w,bars,tag=f"dthr{dthr} dD{dD} fT{fT}",verbose=False)
    res.append((dthr,dD,fT,m['calmar'],m['cagr'],s,m['per_year']))
    print(dthr,dD,fT,f"calmar={m['calmar']:.2f} cagr={m['cagr']*100:.0f} s={s:.2f} ", {k:round(v*100) for k,v in m['per_year'].items()})
