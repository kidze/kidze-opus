from lab import *
def rep(w,label):
    net,turn = sim(w); g,_=sim(w,fee=0); st=stats(net,turn)
    print(label,'| net',gsh(net),'gross',gsh(g),'turn',st['turn_yr'],'calmar',st['calmar'],'cagr',st['cagr'],'sc',st['scale'],'dd1',round(((1+net).cumprod()/(1+net).cumprod().cummax()-1).min(),2), pysharpe(net))
L=[168,336,720]
rep(build(L),'base')
rep(build(L,invvol=True),'invvol')
rep(build(L,volnorm=True,invvol=True),'volnorm+invvol')
rep(build(L,resid=True),'resid')
rep(build(L,resid=True,invvol=True),'resid invvol')
rep(volmanage(build(L)),'base volmanage')
rep(volmanage(build(L,invvol=True)),'invvol volmanage')
rep(volmanage(build(L,resid=True)),'resid volmanage')
