s=open("trendlib.py").read()
s=s.replace('''def signal_B(C, HI, LO, scale=1.0, kk=1.0):
    return blend([sig_chan(C, HI, LO, max(2, int(round(N * scale))), k * kk) for N in (20, 40, 55, 100) for k in (2.0, 3.0)])''','''def signal_B(C, HI, LO, scale=1.0, kk=1.0, Ns=(20, 40, 55, 100), ks=(2.0, 3.0), atrn=20):
    return blend([sig_chan(C, HI, LO, max(2, int(round(N * scale))), k * kk, atrn) for N in Ns for k in ks])''')
s=s.replace("parts.append(signal_B(C, HI, LO, sc, kk))","parts.append(signal_B(C, HI, LO, sc, kk, kw.get('Ns', (20, 40, 55, 100)), kw.get('ks', (2.0, 3.0)), kw.get('atrn', 20)))")
open("trendlib.py","w").write(s)
