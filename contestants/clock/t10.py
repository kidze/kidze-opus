from h import *
import warnings; warnings.filterwarnings("ignore")
src=open('t9.py').read()
exec(src.split("alts=['ada'")[0].replace("exec(open('t7.py').read().split(\"alts=[\")[0].split(\"vol = \")[0])",""))
alts=['ada','doge','xrp','sol']; Es=[17,18,19,20,21,22]
W=night2(alts,Es,(8,12))
ev(W,start="2023-01-01",end="2024-01-01",label="2023 only")
ev(W,start="2020-01-01",end="2024-01-01",label="2020-23")
ev(W,start="2023-01-01",end="2024-01-01",fee=0.002,label="2023 2xfee")
