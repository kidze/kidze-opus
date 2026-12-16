from lab import *
B = blend([sig_chan(N,k) for N in (20,40,55,100) for k in (2,3)])
f=fast(make_w(B,sscale=0.5,vspan=60),start="2020-01-02",end="2023-01-01",dd_target=0.2)
print("PH",PH,frow(f))
