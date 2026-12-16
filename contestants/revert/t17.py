from lib import *
bars=load_dev()
for tf,dn_n in [("15min",4),("1h",4),("1h",2)]:
  for wick in [0.02,0.03,0.05]:
    for dn in [0.04,0.06,0.08]:
      for T in [12,36,72]:
        w=wick_weights(bars,tf=tf,wick=wick,dn_n=dn_n,dn=dn,T=T)
        scored(w,bars,tag=f"{tf} n{dn_n} wick{wick} dn{dn} T{T}")
