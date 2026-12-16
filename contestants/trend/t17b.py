from t17 import *
for a in (10,20,40): tr("B",f"atrn {a}",atrn=a)
tr("B","Ns 10..160",Ns=(10,20,40,80,160))
tr("B","Ns 20,55",Ns=(20,55))
tr("B","single N=40 k=2.5",Ns=(40,),ks=(2.5,))
tr("B","ks 1.5,2,2.5,3,3.5",ks=(1.5,2,2.5,3,3.5))
tr("B","ks 2,3,4",ks=(2,3,4))
tr("B","ks 3",ks=(3.0,))
tr("B","ks 2",ks=(2.0,))
